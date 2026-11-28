"""Exportador HTML: sitio navegable + archivo único para compartir."""
from __future__ import annotations

import html as html_mod
import re
from datetime import date
from pathlib import Path

from .model import Libro
from .styles import CSS_WEB


def _escapar(texto: str) -> str:
    return html_mod.escape(texto or "")


def _anclas(capitulo: dict) -> str:
    """Añade identificadores a los encabezados de nivel 2 para el índice."""
    html = capitulo["html"]
    contador = {"n": 0}

    def reemplazar(m: re.Match[str]) -> str:
        contador["n"] += 1
        titulo = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        from .model import _slug_ancla

        ancla = _slug_ancla(titulo, capitulo["id"])
        return f'<h2 id="{ancla}">{m.group(1)}</h2>'

    return re.sub(r"<h2>(.*?)</h2>", reemplazar, html)


def _pagina_interior(libro: Libro, cuerpo: str, extra_head: str = "") -> str:
    ficha = libro.ficha
    return f"""<!DOCTYPE html>
<html lang="{_escapar(libro.idioma)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_escapar(ficha.get('titulo', 'Libro'))}</title>
<meta name="description" content="{_escapar(ficha.get('descripcion', ''))}">
<meta name="author" content="{_escapar(ficha.get('autor', ''))}">
{cuerpo and ''}{extra_head}
<style>{CSS_WEB}</style>
</head>
<body>
<div class="envoltura">
{cuerpo}
<p class="pie">© {ficha.get('anio', date.today().year)} { _escapar(ficha.get('autor', 'Taller Editorial')) } · Generado con Taller Editorial · Licencia: {_escapar(ficha.get('licencia', 'CC BY-NC-SA 4.0'))}</p>
</div>
</body>
</html>"""


def exportar_html(libro: Libro, destino: Path) -> dict[str, object]:
    """Genera un sitio HTML con portada, índice y un archivo por capítulo."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "capitulos").mkdir(exist_ok=True)

    ficha = libro.ficha
    indice_items = "\n".join(
        f'<li><a href="capitulos/{c["id"]}.html">{_escapar(c["titulo"])}</a> '
        f'<span class="pie">(~{max(1, round(c["palabras"] / 300))} p.)</span></li>'
        for c in libro.capitulos
    )

    indice = f"""
<section class="portada">
  <h1>{_escapar(libro.titulo)}</h1>
  <p class="subtitulo">{_escapar(libro.subtitulo)}</p>
  <p class="meta">{_escapar(libro.autor)} · {ficha.get('anio', date.today().year)} · {ficha.get('edicion', '1.0')}</p>
</section>
<p>{_escapar(ficha.get('descripcion', ''))}</p>
<nav class="indice">
  <h2>Índice</h2>
  <ol>
{indice_items}
  </ol>
</nav>
"""
    if libro.glosario_html:
        indice += '<p><a href="glosario.html">Glosario</a> · <a href="fuentes.html">Fuentes consultadas</a></p>'
    if libro.anexos_html:
        (destino / "anexos.html").write_text(
            _pagina_interior(
                libro,
                f'<section class="portada"><h1>Anexos</h1></section>\n{libro.anexos_html}',
            ),
            encoding="utf-8",
        )

    (destino / "index.html").write_text(_pagina_interior(libro, indice), encoding="utf-8")

    for capitulo in libro.capitulos:
        cuerpo = f"""
<section class="portada">
  <h1>{_escapar(capitulo['titulo'])}</h1>
  <p class="meta">Capítulo {capitulo['indice']} · Estado editorial: {_escapar(capitulo['estado'])}</p>
</section>
{_anclas(capitulo)}
<p class="pie"><a href="../index.html">← Volver al índice</a></p>
"""
        (destino / "capitulos" / f"{capitulo['id']}.html").write_text(
            _pagina_interior(libro, cuerpo), encoding="utf-8"
        )

    if libro.glosario_html:
        (destino / "glosario.html").write_text(
            _pagina_interior(
                libro,
                f'<section class="portada"><h1>Glosario</h1></section>\n{libro.glosario_html}',
            ),
            encoding="utf-8",
        )

    filas = "\n".join(
        f"<tr><td>{_escapar(f.get('id'))}</td><td>{_escapar(f.get('titulo'))}</td>"
        f"<td>{_escapar(f.get('editor', ''))}</td><td>{_escapar(f.get('fecha_publicacion', ''))}</td>"
        f'<td><a href="{_escapar(f.get("url", ""))}">enlace</a></td>'
        f"<td>{_escapar(f.get('consultada', ''))}</td></tr>"
        for f in libro.fuentes
    )
    (destino / "fuentes.html").write_text(
        _pagina_interior(
            libro,
            f"""
<section class="portada"><h1>Fuentes consultadas</h1></section>
<table>
<thead><tr><th>ID</th><th>Título</th><th>Editor</th><th>Fecha</th><th>Enlace</th><th>Consultada</th></tr></thead>
<tbody>{filas}</tbody>
</table>
""",
        ),
        encoding="utf-8",
    )

    # Versión de un solo archivo (fácil de enviar por correo o abrir sin servidor)
    partes = [indice]
    for capitulo in libro.capitulos:
        partes.append(
            f'<section class="portada"><h1>{_escapar(capitulo["titulo"])}</h1>'
            f'<p class="meta">Capítulo {capitulo["indice"]}</p></section>\n{_anclas(capitulo)}'
        )
    if libro.labs_html:
        partes.append(f'<section class="portada"><h1>Laboratorios</h1></section>\n{libro.labs_html}')
    if libro.anexos_html:
        partes.append(f'<section class="portada"><h1>Anexos</h1></section>\n{libro.anexos_html}')
    if libro.glosario_html:
        partes.append(f'<section class="portada"><h1>Glosario</h1></section>\n{libro.glosario_html}')
    if filas:
        partes.append(
            '<section class="portada"><h1>Fuentes consultadas</h1></section>\n'
            "<table>\n"
            "<thead><tr><th>ID</th><th>Título</th><th>Editor</th><th>Fecha</th>"
            "<th>Enlace</th><th>Consultada</th></tr></thead>\n"
            f"<tbody>{filas}</tbody>\n</table>"
        )
    (destino / "libro-completo.html").write_text(_pagina_interior(libro, "\n".join(partes)), encoding="utf-8")

    return {
        "tipo": "html",
        "ruta": str(destino / "index.html"),
        "archivos": sorted(str(p.relative_to(destino)) for p in destino.rglob("*.html")),
    }
