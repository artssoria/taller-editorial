"""Vistas HTML del panel de Taller Editorial (renderizado en el servidor)."""
from __future__ import annotations

import html as html_mod
import json
from datetime import date
from typing import Any

CSS = """
:root{--tinta:#16202c;--gris:#5d6a7a;--acento:#1f6feb;--fondo:#f4f6f9;--borde:#dbe2ea;--ok:#1a7f37;--warn:#b45309;--err:#b42318}
*{box-sizing:border-box}
body{margin:0;font-family:"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:var(--fondo);color:var(--tinta);font-size:16px}
header{background:#0f172a;color:#fff;padding:14px 24px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
header h1{font-size:1.15rem;margin:0}
header .sub{color:#94a3b8;font-size:.9rem}
nav a{color:#cbd5f1;margin-right:14px;text-decoration:none}
nav a:hover{text-decoration:underline}
main{max-width:1180px;margin:22px auto;padding:0 20px 60px}
section.tarjeta{background:#fff;border:1px solid var(--borde);border-radius:10px;padding:18px 20px;margin-bottom:18px}
section.tarjeta h2{margin-top:0;font-size:1.12rem}
table{width:100%;border-collapse:collapse;font-size:.95rem}
th,td{border-bottom:1px solid var(--borde);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f8fafc;font-weight:600}
.pastilla{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.78rem;border:1px solid var(--borde);background:#f8fafc}
.pastilla.borrador{color:#475569}
.pastilla.en_revision{color:#1d4ed8;border-color:#bfdbfe;background:#eff6ff}
.pastilla.cambios_requeridos{color:var(--warn);border-color:#fed7aa;background:#fff7ed}
.pastilla.aprobado{color:var(--ok);border-color:#bbf7d0;background:#f0fdf4}
.pastilla.publicado{color:#fff;background:#0f172a;border-color:#0f172a}
.pastilla.error{color:var(--err);border-color:#fecaca;background:#fef2f2}
.pastilla.ok{color:var(--ok);border-color:#bbf7d0;background:#f0fdf4}
form{margin:0}
label{display:block;font-weight:600;font-size:.9rem;margin:12px 0 4px}
input[type=text],input[type=url],input[type=number],select,textarea{width:100%;padding:8px 10px;border:1px solid #c7d0dc;border-radius:6px;font:inherit;font-size:.95rem;background:#fff}
textarea{min-height:320px;font-family:"Cascadia Mono",Consolas,monospace;font-size:.9rem;line-height:1.5}
button,.boton{background:var(--acento);color:#fff;border:0;border-radius:6px;padding:9px 15px;font:inherit;font-size:.94rem;cursor:pointer;text-decoration:none;display:inline-block}
button.secundario{background:#64748b}button.peligro{background:var(--err)}button.exito{background:var(--ok)}
.fila{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:14px}
.acciones a{margin-right:8px}
.tarjetas{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}
.tarjeta-libro{background:#fff;border:1px solid var(--borde);border-radius:10px;padding:16px}
.tarjeta-libro h3{margin:0 0 6px;font-size:1.05rem}
.tarjeta-libro p{margin:4px 0;color:var(--gris);font-size:.9rem}
.metricas{display:flex;gap:22px;flex-wrap:wrap;margin:10px 0}
.metrica{background:#f8fafc;border:1px solid var(--borde);border-radius:8px;padding:10px 14px;min-width:130px}
.metrica b{display:block;font-size:1.25rem}
.aviso-ok{background:#f0fdf4;border:1px solid #bbf7d0;padding:10px 14px;border-radius:8px}
.aviso-error{background:#fef2f2;border:1px solid #fecaca;padding:10px 14px;border-radius:8px}
.aviso-info{background:#eff6ff;border:1px solid #bfdbfe;padding:10px 14px;border-radius:8px}
code{background:#f1f5f9;padding:1px 5px;border-radius:4px;font-size:.9em}
.mono{font-family:"Cascadia Mono",Consolas,monospace;font-size:.86rem}
"""

NAV = """
<header>
  <div>
    <h1>Taller Editorial</h1>
    <div class="sub">Generador de libros técnicos de ~100 páginas · HTML · EPUB · PDF</div>
  </div>
  <nav>
    <a href="/">Proyectos</a>
    <a href="/proveedores">Proveedores de IA</a>
    <a href="/ayuda">Ayuda</a>
  </nav>
</header>
"""


def e(texto: Any) -> str:
    return html_mod.escape(str(texto if texto is not None else ""))


def pagina(titulo: str, cuerpo: str, mensaje: str = "") -> str:
    bloque = ""
    if mensaje:
        clase = "aviso-error" if mensaje.startswith("!") else "aviso-ok"
        texto = e(mensaje.lstrip("!"))
        bloque = f'<div class="{clase}" style="margin-bottom:16px">{texto}</div>'
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)} · Taller Editorial</title><style>{CSS}</style></head>
<body>{NAV}<main>{bloque}{cuerpo}</main></body></html>"""


def pastel(estado: str) -> str:
    mapa = {
        "borrador": "borrador",
        "en_revision": "en_revision",
        "cambios_requeridos": "cambios_requeridos",
        "aprobado": "aprobado",
        "maquetado": "aprobado",
        "publicado": "publicado",
    }
    return f'<span class="pastilla {mapa.get(estado, "borrador")}">{e(estado.replace("_", " "))}</span>'


# --------------------------------------------------------------------------- inicio


def vista_inicio(proyectos: list[dict[str, Any]], mensaje: str = "") -> str:
    tarjetas = []
    for proyecto in proyectos:
        tarjetas.append(
            f"""<div class="tarjeta-libro">
  <h3><a href="/proyecto/{e(proyecto['slug'])}">{e(proyecto['titulo'])}</a></h3>
  <p>{e(proyecto.get('subtitulo', ''))}</p>
  <div class="metricas" style="gap:12px">
    <div class="metrica"><b>{proyecto['capitulos']}</b>capítulos</div>
    <div class="metrica"><b>{proyecto['palabras']}</b>palabras</div>
    <div class="metrica"><b>{proyecto['fuentes']}</b>fuentes</div>
  </div>
  <p>{pastel(proyecto.get('estado', 'borrador'))} · {proyecto.get('aprobados', 0)} aprobados</p>
</div>"""
        )
    if not tarjetas:
        tarjetas.append(
            '<div class="tarjeta-libro"><p>Todavía no hay libros. Crea el primero con el formulario de abajo.</p></div>'
        )
    cuerpo = f"""
<section class="tarjeta">
  <h2>Crear un libro nuevo</h2>
  <form method="post" action="/proyectos/nuevo">
    <label for="titulo">Título</label>
    <input id="titulo" name="titulo" type="text" required placeholder="Ej.: Ciberseguridad para hogares y negocios">
    <label for="subtitulo">Subtítulo</label>
    <input id="subtitulo" name="subtitulo" type="text" placeholder="Ej.: Guía práctica para ...">
    <label for="tipo">Tipo de libro</label>
    <select id="tipo" name="tipo">
      <option value="mixto">Mixto (conceptos + práctica)</option>
      <option value="conceptual">Conceptual (explicar y entender)</option>
      <option value="procedural">Procedural (hacer y reparar)</option>
      <option value="lenguaje">Lenguaje (inglés técnico)</option>
    </select>
    <label for="audiencia">Audiencia</label>
    <input id="audiencia" name="audiencia" type="text" value="Jóvenes y adultos con dificultades en el trabajo digital y las nuevas tecnologías">
    <div class="fila"><button type="submit">Crear proyecto</button></div>
  </form>
</section>
<section class="tarjeta">
  <h2>Libros</h2>
  <div class="tarjetas">{''.join(tarjetas)}</div>
</section>"""
    return pagina("Proyectos", cuerpo, mensaje)


# --------------------------------------------------------------------------- proyecto


def vista_proyecto(
    proyecto: dict[str, Any],
    temario: dict[str, Any],
    validacion: dict[str, Any] | None,
    mensaje: str = "",
) -> str:
    capitulos = proyecto.get("capitulos_detalle", [])
    filas_cap = "".join(
        f"""<tr>
  <td>{e(c['id'])}</td>
  <td><a href="/proyecto/{e(proyecto['slug'])}/capitulo/{e(c['id'])}">{e(c['titulo'])}</a></td>
  <td>{e(c['palabras'])}</td>
  <td>{pastel(c.get('estado', 'borrador'))}</td>
  <td class="acciones">
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/capitulo/{e(c['id'])}/estado" style="display:inline">
      <input type="hidden" name="estado" value="aprobado"><button class="exito" type="submit">Aprobar</button>
    </form>
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/capitulo/{e(c['id'])}/estado" style="display:inline">
      <input type="hidden" name="estado" value="cambios_requeridos"><button class="secundario" type="submit">Pedir cambios</button>
    </form>
  </td>
</tr>"""
        for c in capitulos
    )

    modulos = temario.get("modulos", [])
    filas_mod = "".join(
        f"""<tr>
  <td>{e(m.get('id'))}</td>
  <td>{e(m.get('titulo'))}</td>
  <td class="mono">{e(' · '.join(m.get('secciones', [])[:4]))}</td>
  <td>
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/redactar/{e(m.get('id'))}">
      <button type="submit">Redactar con IA</button>
    </form>
  </td>
</tr>"""
        for m in modulos
    )

    bloque_validacion = ""
    if validacion:
        filas = []
        for cap in validacion.get("capitulos", []):
            estado = '<span class="pastilla ok">sin errores</span>' if not cap["errores"] else '<span class="pastilla error">con errores</span>'
            detalle = "; ".join(cap["errores"] + cap["avisos"])
            filas.append(f"<tr><td>{e(cap['id'])}</td><td>{e(cap['titulo'])}</td><td>{estado}</td><td>{e(detalle)}</td></tr>")
        paginas = validacion.get("paginas", {})
        bloque_validacion = f"""
<section class="tarjeta">
  <h2>Validación editorial</h2>
  <div class="metricas">
    <div class="metrica"><b>{validacion.get('errores', 0)}</b>errores</div>
    <div class="metrica"><b>{validacion.get('avisos', 0)}</b>avisos</div>
    <div class="metrica"><b>{paginas.get('paginas_estimadas', 0)}</b>páginas estimadas</div>
    <div class="metrica"><b>{paginas.get('objetivo', 100)}</b>páginas objetivo</div>
  </div>
  <table><thead><tr><th>Cap.</th><th>Título</th><th>Estado</th><th>Detalle</th></tr></thead>
  <tbody>{''.join(filas)}</tbody></table>
</section>"""

    cuerpo = f"""
<section class="tarjeta">
  <h2>{e(proyecto['titulo'])}</h2>
  <p>{e(proyecto.get('subtitulo', ''))}</p>
  <div class="metricas">
    <div class="metrica"><b>{proyecto['capitulos']}</b>capítulos</div>
    <div class="metrica"><b>{proyecto['palabras']}</b>palabras</div>
    <div class="metrica"><b>{proyecto['fuentes']}</b>fuentes</div>
    <div class="metrica"><b>{proyecto.get('aprobados', 0)}</b>aprobados</div>
  </div>
  <div class="fila">
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/temario/generar"><button type="submit">Generar temario con IA</button></form>
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/validar"><button class="secundario" type="submit">Validar ahora</button></form>
    <form method="post" action="/proyecto/{e(proyecto['slug'])}/exportar"><button class="exito" type="submit">Exportar HTML · EPUB · PDF</button></form>
  </div>
</section>
{bloque_validacion}
<section class="tarjeta">
  <h2>Temario ({len(modulos)} módulos)</h2>
  <table><thead><tr><th>ID</th><th>Módulo</th><th>Secciones</th><th></th></tr></thead><tbody>{filas_mod or '<tr><td colspan="4">Sin temario. Genera uno o créalo manualmente.</td></tr>'}</tbody></table>
</section>
<section class="tarjeta">
  <h2>Capítulos</h2>
  <table><thead><tr><th>ID</th><th>Título</th><th>Palabras</th><th>Estado</th><th>Acciones</th></tr></thead>
  <tbody>{filas_cap or '<tr><td colspan="5">Todavía no hay capítulos redactados.</td></tr>'}</tbody></table>
</section>
<section class="tarjeta">
  <h2>Fuentes ({proyecto['fuentes']})</h2>
  <form method="post" action="/proyecto/{e(proyecto['slug'])}/fuentes/nueva">
    <label>Título</label><input name="titulo" type="text" required>
    <label>URL</label><input name="url" type="url" required>
    <label>Editor / organización</label><input name="editor" type="text">
    <label>Fecha de publicación</label><input name="fecha_publicacion" type="text" placeholder="2026-01">
    <div class="fila"><button type="submit">Registrar fuente</button></div>
  </form>
</section>
<section class="tarjeta">
  <h2>Exportaciones</h2>
  <p class="mono">export/{e(proyecto['slug'])}.pdf · export/{e(proyecto['slug'])}.epub · export/html/index.html</p>
</section>"""
    return pagina(proyecto["titulo"], cuerpo, mensaje)


def vista_capitulo(
    proyecto: dict[str, Any],
    capitulo: dict[str, Any],
    cuerpo: str,
    validacion: dict[str, Any] | None,
    mensaje: str = "",
) -> str:
    problemas = ""
    if validacion:
        if validacion["errores"]:
            problemas = '<div class="aviso-error"><b>Errores:</b><br>' + "<br>".join(e(x) for x in validacion["errores"]) + "</div>"
        elif validacion["avisos"]:
            problemas = '<div class="aviso-info"><b>Avisos:</b><br>' + "<br>".join(e(x) for x in validacion["avisos"]) + "</div>"
    legibilidad = validacion.get("legibilidad", {}) if validacion else {}
    cuerpo_html = f"""
<section class="tarjeta">
  <h2>{e(capitulo['titulo'])}</h2>
  <p>{pastel(capitulo.get('estado', 'borrador'))} · {capitulo.get('palabras', 0)} palabras
  {('· ilegibilidad ' + str(legibilidad.get('indice', '—')) + ' (' + e(legibilidad.get('nivel', '—')) + ')') if legibilidad else ''}</p>
  {problemas}
  <form method="post" action="/proyecto/{e(proyecto['slug'])}/capitulo/{e(capitulo['id'])}">
    <label>Contenido Markdown</label>
    <textarea name="cuerpo" spellcheck="false">{e(cuerpo)}</textarea>
    <div class="fila">
      <button type="submit" name="accion" value="guardar">Guardar</button>
      <button type="submit" name="accion" value="simplificar" class="secundario">Simplificar con IA</button>
      <button type="submit" name="accion" value="expandir" class="secundario">Ampliar con IA</button>
    </div>
  </form>
</section>"""
    return pagina(capitulo["titulo"], cuerpo_html, mensaje)


def vista_proveedores(proveedores: list[dict[str, Any]], activo: str) -> str:
    filas = []
    for proveedor in proveedores:
        estado = "activo" if proveedor["activo"] else ("disponible" if proveedor["disponible"] else "sin configurar")
        filas.append(
            f"""<tr>
  <td>{e(proveedor['etiqueta'])}<div class="mono">{e(proveedor['nombre'])}</div></td>
  <td class="mono">{e(proveedor['modelo'])}</td>
  <td class="mono">{e(proveedor['base'])}</td>
  <td>{e(estado)}</td>
</tr>"""
        )
    cuerpo = f"""
<section class="tarjeta">
  <h2>Proveedores de IA</h2>
  <p>El motor funciona en <b>modo demostración</b> sin ninguna clave: genera borradores con marcadores
  <code>[PENDIENTE]</code> para que puedas probar el flujo completo. Con una clave, genera texto real.</p>
  <table><thead><tr><th>Proveedor</th><th>Modelo</th><th>Endpoint</th><th>Estado</th></tr></thead><tbody>{''.join(filas)}</tbody></table>
</section>
<section class="tarjeta">
  <h2>Configuración</h2>
  <form method="post" action="/proveedores">
    <label>Proveedor activo</label>
    <select name="activo">
      {''.join(f'<option value="{e(p["nombre"])}" {"selected" if p["nombre"] == activo else ""}>{e(p["etiqueta"])}</option>' for p in proveedores)}
    </select>
    <label>Clave de API (opcional)</label>
    <input name="clave" type="text" placeholder="Se guarda en config/provedores.json con permisos 600">
    <label>Modelo</label>
    <input name="modelo" type="text" placeholder="Se conserva el valor actual si se deja vacío">
    <div class="fila"><button type="submit">Guardar configuración</button></div>
  </form>
</section>"""
    return pagina("Proveedores de IA", cuerpo)


def vista_ayuda() -> str:
    cuerpo = """
<section class="tarjeta">
  <h2>Cómo usar Taller Editorial</h2>
  <ol>
    <li><b>Crea un libro</b> desde la portada (título, subtítulo y tipo).</li>
    <li><b>Genera el temario</b> con IA: son los 10 módulos del libro.</li>
    <li><b>Registra las fuentes</b> que respaldarán el contenido (obligatorio para citar con rigor).</li>
    <li><b>Redacta cada módulo</b> con IA y edítalo a mano en el capítulo.</li>
    <li><b>Valida</b>: el motor comprueba bloques pedagógicos, legibilidad, citas y páginas.</li>
    <li><b>Aprueba</b> cada capítulo (no se exporta nada sin aprobación editorial).</li>
    <li><b>Exporta</b> a HTML, EPUB y PDF desde la ficha del libro.</li>
  </ol>
</section>
<section class="tarjeta">
  <h2>Estructura de un capítulo</h2>
  <p>Cada capítulo debe tener: Objetivos, En palabras simples, Cómo funciona, En la práctica,
  Errores frecuentes, Si algo sale mal, Checklist, Práctica y Mini-test con soluciones.</p>
</section>
<section class="tarjeta">
  <h2>Dónde se guardan las cosas</h2>
  <p class="mono">~/TallerEditorial/proyectos/<libro>/ → ficha.json, temario.json, fuentes.json, cap/, labs/, glosario.md, export/</p>
  <p>Cada libro es un repositorio Git independiente: puedes versionarlo, revisarlo y publicarlo en GitHub.</p>
</section>"""
    return pagina("Ayuda", cuerpo)
