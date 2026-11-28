"""Pipeline editorial: de la ficha temática al libro exportado.

Etapas: ficha → temario → capítulos → validación → revisión humana → exportación.
Cada etapa es idempotente y se puede volver a ejecutar sobre un capítulo.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from . import gitutil, textlint
from .exporters import construir_libro, exportar_libro
from .pedagogy import (
    analizar_legibilidad,
    presupuesto_paginas,
    validar_capitulo,
    validar_glosario,
)
from .pedagogy.prompts import (
    SISTEMA_BASE,
    SISTEMA_TEMARIO,
    prompt_capitulo,
    prompt_expandir,
    prompt_simplificar,
    prompt_temario,
)
from .pdfcore import caracteres_no_winansi
from .project import Project
from .providers import Provider, ProviderError, obtener_proveedor
from .util import ensure_dir, now_iso, read_json, slugify, write_json

MODULOS_POR_LIBRO = 10


class ErrorPipeline(RuntimeError):
    pass


class NoEncontrado(ErrorPipeline):
    """El recurso pedido no existe (proyecto, capítulo o módulo)."""


# --------------------------------------------------------------------------- proyectos


def listar_proyectos(home: Any) -> list[dict[str, Any]]:
    raiz = Path(home) / "proyectos"
    if not raiz.exists():
        return []
    salida = []
    for carpeta in sorted(raiz.iterdir()):
        if not carpeta.is_dir():
            continue
        proyecto = Project(carpeta)
        if not proyecto.existe():
            continue
        resumen = proyecto.resumen()
        resumen["git"] = gitutil.es_repo(carpeta)
        salida.append(resumen)
    return salida


def crear_proyecto(home: Any, ficha: dict[str, Any]) -> Project:
    """Crea un proyecto nuevo (carpeta + repositorio Git + ficha)."""
    raiz = ensure_dir(Path(home) / "proyectos")
    # El slug manda si viene dado: así la carpeta y la ficha no se contradicen.
    slug = slugify(ficha.get("slug") or ficha.get("titulo", "libro"))
    carpeta = raiz / slug
    contador = 1
    while (carpeta / "ficha.json").exists():
        contador += 1
        carpeta = raiz / f"{slug}-{contador}"
    ensure_dir(carpeta)
    proyecto = Project(carpeta)
    ficha = dict(ficha)
    ficha.setdefault("tipo", "mixto")
    ficha.setdefault("idioma", "es")
    ficha.setdefault("paginas_objetivo", 100)
    ficha.setdefault("estado", "en_preparacion")
    ficha.setdefault("creado", now_iso())
    proyecto.guardar_ficha(ficha)
    proyecto.guardar_estado({"capitulos": {}})
    gitutil.init_repo(carpeta, ficha.get("titulo", slug))
    return proyecto


def cargar_proyecto(home: Any, slug: str) -> Project:
    carpeta = Path(home) / "proyectos" / slug
    proyecto = Project(carpeta)
    if not proyecto.existe():
        raise NoEncontrado(f"No existe el proyecto: {slug}")
    return proyecto


# --------------------------------------------------------------------------- temario


def _parsear_json(texto: str) -> dict[str, Any]:
    texto = texto.strip()
    if texto.startswith("```"):
        texto = re.sub(r"^```[a-zA-Z]*\n?", "", texto)
        texto = re.sub(r"\n?```$", "", texto.strip())
    inicio = texto.find("{")
    fin = texto.rfind("}")
    if inicio == -1 or fin == -1:
        raise ErrorPipeline("El modelo no devolvió un JSON válido")
    try:
        return json.loads(texto[inicio : fin + 1])
    except json.JSONDecodeError as exc:
        raise ErrorPipeline(f"JSON inválido del modelo: {exc}") from exc


def generar_temario(proyecto: Project, provider: Provider, num_modulos: int = MODULOS_POR_LIBRO) -> dict[str, Any]:
    ficha = proyecto.ficha()
    respuesta = provider.chat(
        SISTEMA_TEMARIO,
        prompt_temario(ficha, num_modulos),
        temperature=0.5,
        max_tokens=4000,
        json_mode=True,
    )
    datos = _parsear_json(respuesta.texto)
    modulos = datos.get("modulos") or []
    if not modulos:
        raise ErrorPipeline("El temario generado no contiene módulos")
    for indice, modulo in enumerate(modulos, start=1):
        modulo.setdefault("id", f"{indice:02d}")
        modulo.setdefault("titulo", f"Módulo {indice}")
        modulo.setdefault("secciones", [])
        modulo.setdefault("objetivos", [])
        modulo.setdefault("practica", "")
    temario = {
        "modulos": modulos,
        "generado": now_iso(),
        "proveedor": respuesta.proveedor,
        "modelo": respuesta.modelo,
    }
    proyecto.guardar_temario(temario)
    gitutil.commit(proyecto.root, f"Genera temario ({len(modulos)} módulos)")
    return temario


def guardar_temario_manual(proyecto: Project, modulos: list[dict[str, Any]]) -> dict[str, Any]:
    for indice, modulo in enumerate(modulos, start=1):
        modulo.setdefault("id", f"{indice:02d}")
    temario = {"modulos": modulos, "generado": now_iso(), "origen": "manual"}
    proyecto.guardar_temario(temario)
    gitutil.commit(proyecto.root, "Actualiza temario manualmente")
    return temario


# --------------------------------------------------------------------------- capítulos


def redactar_capitulo(
    proyecto: Project,
    modulo: dict[str, Any],
    provider: Provider,
    *,
    capitulo_previo: str = "",
) -> dict[str, Any]:
    ficha = proyecto.ficha()
    fuentes = proyecto.fuentes()
    respuesta = provider.chat(
        SISTEMA_BASE,
        prompt_capitulo(ficha, modulo, fuentes, capitulo_previo, ficha.get("tipo", "mixto")),
        temperature=0.55,
        max_tokens=6000,
    )
    cuerpo = respuesta.texto.strip()
    if cuerpo.startswith("```"):
        cuerpo = re.sub(r"^```[a-zA-Z]*\n?", "", cuerpo)
        cuerpo = re.sub(r"\n?```$", "", cuerpo.strip())
    capitulo = proyecto.guardar_capitulo(
        modulo.get("id", "01"),
        modulo.get("titulo", "Capítulo"),
        cuerpo,
        extra={"modulo": modulo.get("id"), "proveedor": respuesta.proveedor, "modelo": respuesta.modelo},
    )
    proyecto.set_capitulo_estado(capitulo.id, "borrador", nota="Generado con IA", autor=respuesta.proveedor)
    gitutil.commit(proyecto.root, f"Redacta capítulo {capitulo.id}: {capitulo.titulo}")
    return capitulo.to_dict()


def reescribir_capitulo(
    proyecto: Project,
    capitulo_id: str,
    provider: Provider,
    modo: str,
    instrucciones: str = "",
) -> dict[str, Any]:
    capitulo = proyecto.capitulo(capitulo_id)
    if capitulo is None:
        raise ErrorPipeline(f"No existe el capítulo {capitulo_id}")
    legibilidad = analizar_legibilidad(capitulo.cuerpo)
    if modo == "simplificar":
        prompt = prompt_simplificar(capitulo.cuerpo, legibilidad["indice"])
        system = SISTEMA_BASE
    elif modo == "expandir":
        prompt = prompt_expandir(capitulo.cuerpo, instrucciones or "Añade más ejemplos y práctica guiada.")
        system = SISTEMA_BASE
    else:
        raise ErrorPipeline(f"Modo no soportado: {modo}")
    respuesta = provider.chat(system, prompt, temperature=0.5, max_tokens=6000)
    cuerpo = respuesta.texto.strip()
    if cuerpo.startswith("```"):
        cuerpo = re.sub(r"^```[a-zA-Z]*\n?", "", cuerpo)
        cuerpo = re.sub(r"\n?```$", "", cuerpo.strip())
    nuevo = proyecto.guardar_capitulo(capitulo.id, capitulo.titulo, cuerpo, extra=capitulo.meta)
    proyecto.set_capitulo_estado(capitulo.id, "en_revision", nota=f"Reescrito ({modo})", autor=respuesta.proveedor)
    gitutil.commit(proyecto.root, f"Reescribe capítulo {capitulo.id} ({modo})")
    return nuevo.to_dict()


# --------------------------------------------------------------------------- validación


def _contar_palabras(texto: str) -> int:
    return len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", texto))


def validar_proyecto(proyecto: Project) -> dict[str, Any]:
    tipo = proyecto.ficha().get("tipo", "mixto")
    fuentes = proyecto.fuentes()
    resultados = []
    for capitulo in proyecto.capitulos():
        informe = validar_capitulo(capitulo.cuerpo, tipo=tipo, fuentes=fuentes)
        # Texto corrupto: alfabetos ajenos o mezclas de idiomas. Un error
        # bloquea la exportación; un aviso (palabra en inglés) es una
        # recomendación para el editor.
        for problema in textlint.revisar_texto(capitulo.cuerpo, f"cap/{capitulo.slug}.md"):
            if problema["nivel"] == "error":
                informe["errores"].append(f"Texto corrupto: {problema['detalle']}")
            else:
                informe["avisos"].append(f"Texto sospechoso: {problema['detalle']}")
        resultados.append({"id": capitulo.id, "titulo": capitulo.titulo, **informe})
    glosario = validar_glosario(
        "\n".join(c.cuerpo for c in proyecto.capitulos()), proyecto.glosario()
    )
    palabras_capitulos = sum(c.palabras for c in proyecto.capitulos())
    palabras_labs = sum(_contar_palabras(lab.read_text(encoding="utf-8")) for lab in proyecto.labs())
    palabras_anexos = sum(
        _contar_palabras(anexo.read_text(encoding="utf-8")) for anexo in proyecto.anexos()
    )
    palabras_glosario = _contar_palabras(proyecto.glosario())
    palabras = palabras_capitulos + palabras_labs + palabras_anexos + palabras_glosario
    paginas = presupuesto_paginas(
        palabras, objetivo=proyecto.ficha().get("paginas_objetivo", 100)
    )
    errores = sum(len(r["errores"]) for r in resultados)
    avisos = sum(len(r["avisos"]) for r in resultados)
    # El PDF usa fuentes WinAnsi: los caracteres que no caben avisan aquí y
    # bloquean la exportación del PDF.
    texto_completo = "\n".join(
        [c.cuerpo for c in proyecto.capitulos()]
        + [proyecto.glosario()]
        + [lab.read_text(encoding="utf-8") for lab in proyecto.labs()]
        + [anexo.read_text(encoding="utf-8") for anexo in proyecto.anexos()]
    )
    fuera_de_winansi = caracteres_no_winansi(texto_completo)
    if fuera_de_winansi:
        avisos += 1
    return {
        "proyecto": proyecto.root.name,
        "capitulos": resultados,
        "glosario": glosario,
        "paginas": paginas,
        "volumen": {
            "capitulos": palabras_capitulos,
            "laboratorios": palabras_labs,
            "anexos": palabras_anexos,
            "glosario": palabras_glosario,
            "total": palabras,
        },
        "pdf": {
            "ok": not fuera_de_winansi,
            "caracteres_no_winansi": fuera_de_winansi,
        },
        "errores": errores,
        "avisos": avisos,
        "ok": errores == 0 and glosario["ok"],
        "generado": now_iso(),
    }


def aprobar_capitulo(proyecto: Project, capitulo_id: str, nota: str = "", autor: str = "editor") -> None:
    proyecto.set_capitulo_estado(capitulo_id, "aprobado", nota=nota, autor=autor)
    gitutil.commit(proyecto.root, f"Aprueba capítulo {capitulo_id}")


def rechazar_capitulo(proyecto: Project, capitulo_id: str, nota: str = "", autor: str = "editor") -> None:
    proyecto.set_capitulo_estado(capitulo_id, "cambios_requeridos", nota=nota, autor=autor)
    gitutil.commit(proyecto.root, f"Solicita cambios en capítulo {capitulo_id}")


# --------------------------------------------------------------------------- exportación


def comprobar_exportacion(proyecto: Project) -> dict[str, Any]:
    """Comprueba si el libro puede exportarse.

    Regla dura del producto: no se exporta nada que no haya pasado la
    validación ni la revisión humana. Devuelve los motivos concretos para que
    el editor sepa qué corregir.
    """
    informe = validar_proyecto(proyecto)
    capitulos = proyecto.capitulos()
    problemas: list[str] = []
    if not capitulos:
        problemas.append("El proyecto no tiene capítulos.")
    if informe["errores"]:
        problemas.append(f"La validación tiene {informe['errores']} errores.")
    pendientes = [c.id for c in capitulos if c.estado != "aprobado"]
    if pendientes:
        problemas.append(
            "Capítulos sin aprobar: " + ", ".join(pendientes) + ". Aprueba cada uno antes de exportar."
        )
    return {"ok": not problemas, "problemas": problemas, "informe": informe}


def exportar(proyecto: Project, formatos: list[str] | None = None, tag: str = "") -> dict[str, Any]:
    formatos = formatos or ["html", "epub", "pdf"]
    comprobacion = comprobar_exportacion(proyecto)
    if not comprobacion["ok"]:
        raise ErrorPipeline("No se puede exportar: " + " ".join(comprobacion["problemas"]))
    resultado = exportar_libro(proyecto, formatos)
    ficha = proyecto.ficha()
    ficha["estado"] = "publicado"
    ficha["ultima_exportacion"] = now_iso()
    proyecto.guardar_ficha(ficha)
    gitutil.commit(proyecto.root, "Exporta el libro")
    if tag:
        try:
            gitutil.tag(proyecto.root, tag, f"Publicación {tag}")
        except gitutil.GitError:
            pass
    return resultado


def registrar_fuente(proyecto: Project, datos: dict[str, Any]) -> dict[str, Any]:
    from .research import registrar_fuente as registrar

    fuentes = proyecto.fuentes()
    fuente = registrar(
        proyecto.root,
        fuentes,
        titulo=datos.get("titulo", "Fuente sin título"),
        url=datos.get("url", ""),
        editor=datos.get("editor", ""),
        fecha_publicacion=datos.get("fecha_publicacion", ""),
        tipo=datos.get("tipo", "web"),
        notas=datos.get("notas", ""),
        claims=datos.get("claims", []),
        descargar_archivo=bool(datos.get("descargar", True)),
    )
    proyecto.guardar_fuentes(fuentes)
    gitutil.commit(proyecto.root, f"Añade fuente {fuente['id']}")
    return fuente


def eliminar_fuente(proyecto: Project, fuente_id: str) -> bool:
    fuentes = proyecto.fuentes()
    restantes = [f for f in fuentes if str(f.get("id", "")).upper() != fuente_id.upper()]
    if len(restantes) == len(fuentes):
        return False
    proyecto.guardar_fuentes(restantes)
    gitutil.commit(proyecto.root, f"Elimina fuente {fuente_id}")
    return True


# --------------------------------------------------------------------------- glosario


def regenerar_glosario(proyecto: Project, provider: Provider) -> str:
    """Pide al modelo un borrador de glosario a partir de los capítulos."""
    cuerpo = "\n\n".join(c.cuerpo for c in proyecto.capitulos())
    legibilidad = analizar_legibilidad(cuerpo)
    prompt = f"""Genera un glosario en Markdown para este material.

Formato EXACTO: una tabla con dos columnas:

| Término | Definición |
| --- | --- |
| Ejemplo | Definición en una frase sencilla (máximo 25 palabras). |

Reglas:
- Entre 40 y 90 términos, ordenados alfabéticamente.
- Solo términos que aparecen realmente en el texto.
- Definiciones en lenguaje sencillo, sin jerga innecesaria.
- Sin numeración ni encabezados extra.

TEXTO DEL MATERIAL (extracto):
{cuerpo[:12000]}"""
    respuesta = provider.chat(SISTEMA_BASE, prompt, temperature=0.3, max_tokens=4000)
    texto = respuesta.texto.strip()
    if not texto.lstrip().startswith("|"):
        lineas = [l for l in texto.splitlines() if l.strip().startswith("|")]
        texto = "\n".join(lineas)
    proyecto.guardar_glosario(texto)
    gitutil.commit(proyecto.root, "Regenera glosario")
    return texto
