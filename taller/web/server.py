"""Servidor web local (solo biblioteca estándar).

La interfaz se abre en el navegador y permite cargar datos, revisar el
contenido y exportar el libro. Se enlaza a 127.0.0.1 por defecto.
"""
from __future__ import annotations

import json
import mimetypes
import os
import re
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable

from .. import gitutil, pipeline
from ..config import SETTINGS, Settings
from ..pedagogy import validar_capitulo
from ..project import Project
from ..providers import cargar_config, guardar_config, listar_proveedores, obtener_proveedor
from ..util import now_iso
from . import ui

RUTAS: dict[str, dict[str, Any]] = {}


def ruta(metodo: str, patron: str) -> Callable:
    def decorador(funcion: Callable) -> Callable:
        clave = metodo.upper()
        RUTAS.setdefault(clave, {})[patron] = funcion
        return funcion

    return decorador


def _compilar_patron(patron: str) -> re.Pattern[str]:
    """Convierte el patrón de una ruta en una expresión regular.

    `{nombre}` captura un segmento; `{ruta}` captura el resto de la ruta, para
    poder servir archivos que están en subcarpetas.
    """

    def sustituir(coincidencia: re.Match[str]) -> str:
        clave = coincidencia.group(1)
        if clave == "ruta":
            return r"(?P<ruta>.+)"
        return rf"(?P<{clave}>[^/]+)"

    return re.compile("^" + re.sub(r"\{(\w+)\}", sustituir, patron) + "$")


class Handler(BaseHTTPRequestHandler):
    server_version = "TallerEditorial/1.0"
    settings: Settings = SETTINGS

    # ---------------------------------------------------------------- helpers
    def log_message(self, formato: str, *args: Any) -> None:  # noqa: A003
        if os.environ.get("TALLER_VERBOSE"):
            super().log_message(formato, *args)

    def _enviar(self, cuerpo: bytes, status: int = 200, tipo: str = "text/html; charset=utf-8") -> None:
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def _html(self, contenido: str, status: int = 200) -> None:
        self._enviar(contenido.encode("utf-8"), status)

    def _json(self, datos: Any, status: int = 200) -> None:
        self._enviar(
            json.dumps(datos, ensure_ascii=False, indent=2).encode("utf-8"), status, "application/json; charset=utf-8"
        )

    def _redirigir(self, destino: str, mensaje: str = "") -> None:
        url = destino
        if mensaje:
            url += ("&" if "?" in destino else "?") + "msg=" + urllib.parse.quote(mensaje)
        self.send_response(303)
        self.send_header("Location", url)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _cuerpo_form(self) -> dict[str, str]:
        largo = int(self.headers.get("Content-Length") or 0)
        crudo = self.rfile.read(largo).decode("utf-8") if largo else ""
        return {k: v[0] for k, v in urllib.parse.parse_qs(crudo).items()}

    def _cuerpo_json(self) -> dict[str, Any]:
        largo = int(self.headers.get("Content-Length") or 0)
        if not largo:
            return {}
        try:
            return json.loads(self.rfile.read(largo).decode("utf-8"))
        except json.JSONDecodeError:
            return {}

    def _params(self) -> dict[str, str]:
        partes = urllib.parse.urlparse(self.path)
        return {k: v[0] for k, v in urllib.parse.parse_qs(partes.query).items()}

    # ---------------------------------------------------------------- routing
    def _resolver(self) -> tuple[Callable | None, dict[str, str]]:
        partes = urllib.parse.urlparse(self.path)
        camino = urllib.parse.unquote(partes.path).rstrip("/") or "/"
        for patron, funcion in RUTAS.get(self.command, {}).items():
            coincidencia = _compilar_patron(patron).match(camino)
            if coincidencia:
                return funcion, coincidencia.groupdict()
        return None, {}

    def do_GET(self) -> None:  # noqa: N802
        funcion, params = self._resolver()
        if funcion is None:
            self._html(ui.pagina("No encontrado", "<section class='tarjeta'><h2>404</h2><p>Ruta no encontrada.</p></section>"), 404)
            return
        try:
            funcion(self, **params)
        except pipeline.NoEncontrado as exc:
            self._html(
                ui.pagina("No encontrado", f"<section class='tarjeta'><h2>404</h2><p>{ui.e(exc)}</p></section>"),
                404,
            )
        except Exception as exc:  # noqa: BLE001
            self._html(
                ui.pagina("Error", f"<section class='tarjeta'><h2>Error</h2><p>{ui.e(exc)}</p></section>"), 500
            )

    do_HEAD = do_GET

    def do_POST(self) -> None:  # noqa: N802
        funcion, params = self._resolver()
        if funcion is None:
            self._html(ui.pagina("No encontrado", "<section class='tarjeta'><h2>404</h2></section>"), 404)
            return
        try:
            funcion(self, **params)
        except pipeline.ErrorPipeline as exc:
            self._redirigir(self._destino_error(), f"!{exc}")
        except Exception as exc:  # noqa: BLE001
            self._redirigir(self._destino_error(), f"!{exc}")

    def _destino_error(self) -> str:
        """Página a la que volver cuando una acción falla.

        Las rutas de acción cuelgan del proyecto (`/proyecto/<slug>/...`), así
        que el error se muestra en la ficha del proyecto y no en un 404.
        """
        camino = urllib.parse.urlparse(self.path).path.rstrip("/")
        partes = [p for p in camino.split("/") if p]
        if len(partes) >= 2 and partes[0] == "proyecto":
            return f"/proyecto/{partes[1]}"
        return "/"


# --------------------------------------------------------------------------- rutas


@ruta("GET", "/")
def inicio(handler: Handler) -> None:
    proyectos = pipeline.listar_proyectos(handler.settings.home)
    handler._html(ui.vista_inicio(proyectos, handler._params().get("msg", "")))


@ruta("GET", "/ayuda")
def ayuda(handler: Handler) -> None:
    handler._html(ui.vista_ayuda())


@ruta("GET", "/proveedores")
def proveedores(handler: Handler) -> None:
    config = cargar_config(handler.settings.home)
    handler._html(ui.vista_proveedores(listar_proveedores(handler.settings.home), config.get("activo", "demo")))


@ruta("POST", "/proveedores")
def guardar_proveedores(handler: Handler) -> None:
    form = handler._cuerpo_form()
    config = cargar_config(handler.settings.home)
    activo = form.get("activo", "demo")
    config["activo"] = activo
    entrada = config.setdefault("proveedores", {}).setdefault(activo, {})
    if form.get("clave"):
        entrada["clave"] = form["clave"].strip()
    if form.get("modelo"):
        entrada["modelo"] = form["modelo"].strip()
    guardar_config(handler.settings.home, config)
    handler._redirigir("/proveedores", "Configuración guardada")


@ruta("POST", "/proyectos/nuevo")
def nuevo_proyecto(handler: Handler) -> None:
    form = handler._cuerpo_form()
    ficha = {
        "titulo": form.get("titulo", "Libro sin título").strip(),
        "subtitulo": form.get("subtitulo", "").strip(),
        "tipo": form.get("tipo", "mixto"),
        "audiencia": form.get("audiencia", "").strip(),
        "idioma": "es",
        "paginas_objetivo": 100,
        "autor": "Taller Editorial",
        "editorial": "Taller Editorial",
        "licencia": "CC BY-NC-SA 4.0",
    }
    proyecto = pipeline.crear_proyecto(handler.settings.home, ficha)
    handler._redirigir(f"/proyecto/{proyecto.root.name}", "Proyecto creado")


@ruta("GET", "/proyecto/{slug}")
def ver_proyecto(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    validacion = None
    if handler._params().get("validado"):
        validacion = pipeline.validar_proyecto(proyecto)
    handler._html(
        ui.vista_proyecto(
            proyecto.resumen(), proyecto.temario(), validacion, handler._params().get("msg", "")
        )
    )


@ruta("POST", "/proyecto/{slug}/temario/generar")
def generar_temario(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    provider = obtener_proveedor(handler.settings.home)
    pipeline.generar_temario(proyecto, provider)
    handler._redirigir(f"/proyecto/{slug}", "Temario generado")


@ruta("POST", "/proyecto/{slug}/redactar/{modulo_id}")
def redactar(handler: Handler, slug: str, modulo_id: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    temario = proyecto.temario()
    modulo = next((m for m in temario.get("modulos", []) if str(m.get("id")) == str(modulo_id)), None)
    if modulo is None:
        raise pipeline.NoEncontrado(f"No existe el módulo {modulo_id}")
    provider = obtener_proveedor(handler.settings.home)
    anterior = ""
    capitulos = proyecto.capitulos()
    if capitulos:
        anterior = capitulos[-1].cuerpo[:2000]
    pipeline.redactar_capitulo(proyecto, modulo, provider, capitulo_previo=anterior)
    handler._redirigir(f"/proyecto/{slug}", "Capítulo redactado")


@ruta("GET", "/proyecto/{slug}/capitulo/{capitulo_id}")
def ver_capitulo(handler: Handler, slug: str, capitulo_id: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    capitulo = proyecto.capitulo(capitulo_id)
    if capitulo is None:
        raise pipeline.NoEncontrado(f"No existe el capítulo {capitulo_id}")
    validacion = validar_capitulo(
        capitulo.cuerpo,
        tipo=proyecto.ficha().get("tipo", "mixto"),
        fuentes=proyecto.fuentes(),
    )
    handler._html(
        ui.vista_capitulo(
            proyecto.resumen(),
            capitulo.to_dict(),
            capitulo.cuerpo,
            validacion,
            handler._params().get("msg", ""),
        )
    )


@ruta("POST", "/proyecto/{slug}/capitulo/{capitulo_id}")
def guardar_capitulo(handler: Handler, slug: str, capitulo_id: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    form = handler._cuerpo_form()
    capitulo = proyecto.capitulo(capitulo_id)
    if capitulo is None:
        raise pipeline.NoEncontrado(f"No existe el capítulo {capitulo_id}")
    accion = form.get("accion", "guardar")
    if accion == "guardar":
        proyecto.guardar_capitulo(capitulo.id, capitulo.titulo, form.get("cuerpo", ""), extra=capitulo.meta)
        proyecto.set_capitulo_estado(capitulo.id, "en_revision", nota="Edición manual", autor="editor")
        gitutil.commit(proyecto.root, f"Edita capítulo {capitulo.id}")
        handler._redirigir(f"/proyecto/{slug}/capitulo/{capitulo_id}", "Capítulo guardado")
    else:
        provider = obtener_proveedor(handler.settings.home)
        pipeline.reescribir_capitulo(proyecto, capitulo_id, provider, accion)
        handler._redirigir(f"/proyecto/{slug}/capitulo/{capitulo_id}", "Capítulo reescrito")


@ruta("POST", "/proyecto/{slug}/capitulo/{capitulo_id}/estado")
def cambiar_estado(handler: Handler, slug: str, capitulo_id: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    form = handler._cuerpo_form()
    estado = form.get("estado", "borrador")
    nota = form.get("nota", "")
    if estado == "aprobado":
        pipeline.aprobar_capitulo(proyecto, capitulo_id, nota)
    else:
        proyecto.set_capitulo_estado(capitulo_id, estado, nota=nota, autor="editor")
        gitutil.commit(proyecto.root, f"Cambia estado del capítulo {capitulo_id} a {estado}")
    handler._redirigir(f"/proyecto/{slug}", f"Capítulo {capitulo_id}: {estado}")


@ruta("POST", "/proyecto/{slug}/validar")
def validar(handler: Handler, slug: str) -> None:
    pipeline.cargar_proyecto(handler.settings.home, slug)
    handler._redirigir(f"/proyecto/{slug}?validado=1", "Validación ejecutada")


@ruta("POST", "/proyecto/{slug}/fuentes/nueva")
def nueva_fuente(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    form = handler._cuerpo_form()
    pipeline.registrar_fuente(
        proyecto,
        {
            "titulo": form.get("titulo", ""),
            "url": form.get("url", ""),
            "editor": form.get("editor", ""),
            "fecha_publicacion": form.get("fecha_publicacion", ""),
            "descargar": True,
        },
    )
    handler._redirigir(f"/proyecto/{slug}", "Fuente registrada")


@ruta("POST", "/proyecto/{slug}/exportar")
def exportar_libro(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    formatos = handler._cuerpo_form().get("formatos", "html,epub,pdf").split(",")
    pipeline.exportar(proyecto, formatos)
    handler._redirigir(f"/proyecto/{slug}", "Libro exportado a HTML, EPUB y PDF")


@ruta("GET", "/descargar/{slug}/{ruta}")
def descargar(handler: Handler, slug: str, ruta: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    base = (proyecto.export_dir).resolve()
    if ruta == "html.zip":
        handler._enviar(_zip_html(base / "html"), 200, "application/zip")
        return
    objetivo = (base / ruta).resolve()
    if not objetivo.is_relative_to(base) or not objetivo.is_file():
        handler._html(ui.pagina("No encontrado", "<section class='tarjeta'><h2>404</h2></section>"), 404)
        return
    tipo = mimetypes.guess_type(str(objetivo))[0] or "application/octet-stream"
    handler._enviar(objetivo.read_bytes(), 200, tipo)


def _zip_html(carpeta: Path) -> bytes:
    """Empaqueta la exportación HTML para poderla descargar entera."""
    import io
    import zipfile

    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as archivo:
        if carpeta.is_dir():
            for item in sorted(carpeta.rglob("*")):
                if item.is_file():
                    archivo.write(item, str(Path("html") / item.relative_to(carpeta)))
    return memoria.getvalue()


@ruta("GET", "/api/proyectos")
def api_proyectos(handler: Handler) -> None:
    handler._json(pipeline.listar_proyectos(handler.settings.home))


@ruta("GET", "/api/proyecto/{slug}")
def api_proyecto(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    handler._json(
        {
            "resumen": proyecto.resumen(),
            "ficha": proyecto.ficha(),
            "temario": proyecto.temario(),
            "fuentes": proyecto.fuentes(),
            "capitulos": [c.to_dict() for c in proyecto.capitulos()],
            "git": {"log": gitutil.log(proyecto.root, 10), "tags": gitutil.tags(proyecto.root)},
        }
    )


@ruta("GET", "/api/proyecto/{slug}/capitulo/{capitulo_id}")
def api_capitulo(handler: Handler, slug: str, capitulo_id: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    capitulo = proyecto.capitulo(capitulo_id)
    if capitulo is None:
        handler._json({"error": "capítulo no encontrado"}, 404)
        return
    validacion = validar_capitulo(
        capitulo.cuerpo, tipo=proyecto.ficha().get("tipo", "mixto"), fuentes=proyecto.fuentes()
    )
    handler._json({"capitulo": capitulo.to_dict(), "markdown": capitulo.cuerpo, "validacion": validacion})


@ruta("GET", "/api/proyecto/{slug}/validacion")
def api_validacion(handler: Handler, slug: str) -> None:
    proyecto = pipeline.cargar_proyecto(handler.settings.home, slug)
    handler._json(pipeline.validar_proyecto(proyecto))


@ruta("GET", "/api/proveedores")
def api_proveedores(handler: Handler) -> None:
    handler._json(listar_proveedores(handler.settings.home))


@ruta("GET", "/api/salud")
def api_salud(handler: Handler) -> None:
    handler._json({"ok": True, "servicio": "taller-editorial", "hora": now_iso()})


def iniciar(host: str | None = None, port: int | None = None, abrir: bool | None = None) -> ThreadingHTTPServer:
    settings = SETTINGS
    host = host or settings.host
    port = port or settings.port
    abrir = settings.open_browser if abrir is None else abrir
    Handler.settings = settings
    servidor = ThreadingHTTPServer((host, port), Handler)
    if abrir:
        threading.Timer(1.0, lambda: webbrowser.open(f"http://{host}:{port}/")).start()
    return servidor
