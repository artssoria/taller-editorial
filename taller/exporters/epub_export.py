"""Exportador EPUB 3 (escritura directa del contenedor ZIP, sin dependencias)."""
from __future__ import annotations

import html as html_mod
import re
import zipfile
from datetime import date
from pathlib import Path

from .model import Libro
from .styles import CSS_EPUB

CONTAINER_XML = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""


def _escapar(texto: str) -> str:
    return html_mod.escape(texto or "", quote=False)


def _escapar_attr(texto: str) -> str:
    return html_mod.escape(texto or "", quote=True)


def html_a_xhtml(cuerpo: str, titulo: str, idioma: str = "es") -> str:
    """Convierte el HTML generado a un XHTML válido para EPUB."""
    cuerpo = re.sub(r"<hr\s*/?>", "<hr/>", cuerpo)
    cuerpo = re.sub(r"<img([^>]*?)/?>", lambda m: f"<img{m.group(1).rstrip('/')}/>", cuerpo)
    cuerpo = re.sub(r"<br\s*/?>", "<br/>", cuerpo)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{_escapar_attr(idioma)}" lang="{_escapar_attr(idioma)}">
<head>
<meta charset="utf-8"/>
<title>{_escapar(titulo)}</title>
<link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{cuerpo}
</body>
</html>"""


def exportar_epub(libro: Libro, destino: Path) -> dict[str, object]:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    ficha = libro.ficha
    identificador = ficha.get("isbn") or f"taller-{libro.titulo.lower().replace(' ', '-')[:40]}"

    items: list[tuple[str, str, str]] = []  # (id, href, titulo)
    capitulos_xhtml: dict[str, str] = {}

    # Portada
    portada_xhtml = f"""<section class="portada">
<h1>{_escapar(libro.titulo)}</h1>
<p><em>{_escapar(libro.subtitulo)}</em></p>
<p>{_escapar(libro.autor)}</p>
<p>{ficha.get('anio', date.today().year)}</p>
</section>"""
    capitulos_xhtml["portada"] = portada_xhtml
    items.append(("portada", "portada.xhtml", "Portada"))

    # Preliminares: cómo usar el libro
    como_usar = f"""
<h1>Cómo usar este libro</h1>
<p>{_escapar(ficha.get('descripcion', ''))}</p>
<p>Lee los capítulos en orden. Cada capítulo termina con un checklist, una práctica y un
mini-test con soluciones. Si una sección te cuesta, vuelve al ejemplo práctico antes de seguir.</p>
<ul>
<li><strong>Objetivos:</strong> al final de cada capítulo sabrás qué hacer.</li>
<li><strong>En la práctica:</strong> pasos numerados, sin teoría unnecessary.</li>
<li><strong>Si algo sale mal:</strong> la vía de recuperación cuando el paso no funciona.</li>
<li><strong>Checklist y mini-test:</strong> para comprobar que lo aprendiste.</li>
</ul>
"""
    if libro.advertencias:
        bloques = "\n".join(f"<p class='advertencia'>{_escapar(a)}</p>" for a in libro.advertencias)
        como_usar += f"<h2>Advertencias de seguridad</h2>{bloques}"
    capitulos_xhtml["como-usar"] = como_usar
    items.append(("como-usar", "como-usar.xhtml", "Cómo usar este libro"))

    # Capítulos
    for capitulo in libro.capitulos:
        cuerpo = f"<h1>{_escapar(capitulo['titulo'])}</h1>\n{capitulo['html']}"
        capitulos_xhtml[capitulo["id"]] = cuerpo
        items.append((capitulo["id"], f"{capitulo['id']}.xhtml", capitulo["titulo"]))

    if libro.glosario_html:
        cuerpo = f"<h1>Glosario</h1>\n{libro.glosario_html}"
        capitulos_xhtml["glosario"] = cuerpo
        items.append(("glosario", "glosario.xhtml", "Glosario"))

    if libro.labs_html:
        cuerpo = f"<h1>Laboratorios</h1>\n{libro.labs_html}"
        capitulos_xhtml["laboratorios"] = cuerpo
        items.append(("laboratorios", "laboratorios.xhtml", "Laboratorios"))

    if libro.anexos_html:
        cuerpo = f"<h1>Anexos</h1>\n{libro.anexos_html}"
        capitulos_xhtml["anexos"] = cuerpo
        items.append(("anexos", "anexos.xhtml", "Anexos"))

    # Fuentes
    filas = []
    for fuente in libro.fuentes:
        filas.append(
            f"<tr><td>{_escapar(fuente.get('id'))}</td><td>{_escapar(fuente.get('titulo'))}</td>"
            f"<td>{_escapar(fuente.get('editor', ''))}</td><td>{_escapar(fuente.get('fecha_publicacion', ''))}</td>"
            f'<td><a href="{_escapar_attr(fuente.get("url", ""))}">{_escapar(fuente.get("url", ""))}</a></td></tr>'
        )
    if filas:
        cuerpo = (
            "<h1>Fuentes consultadas</h1>\n<table><thead><tr><th>ID</th><th>Título</th><th>Editor</th>"
            f"<th>Fecha</th><th>Enlace</th></tr></thead><tbody>{''.join(filas)}</tbody></table>"
        )
        capitulos_xhtml["fuentes"] = cuerpo
        items.append(("fuentes", "fuentes.xhtml", "Fuentes consultadas"))

    # nav.xhtml
    nav_items = "\n".join(
        f'<li><a href="{_escapar_attr(href)}">{_escapar(titulo)}</a></li>' for _, href, titulo in items
    )
    nav = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="es">
<head><meta charset="utf-8"/><title>Índice</title></head>
<body>
<nav epub:type="toc" id="toc">
<h1>Índice</h1>
<ol>
{nav_items}
</ol>
</nav>
</body>
</html>"""

    # toc.ncx (compatibilidad con lectores antiguos)
    ncx_points = []
    for indice, (item_id, href, titulo) in enumerate(items, start=1):
        ncx_points.append(
            f'<navPoint id="np{indice}" playOrder="{indice}"><navLabel><text>{_escapar(titulo)}</text>'
            f'</navLabel><content src="{_escapar_attr(href)}"/></navPoint>'
        )
    ncx = f"""<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
<head><meta name="dtb:uid" content="{_escapar_attr(identificador)}"/><meta name="dtb:depth" content="1"/>
<docTitle><text>{_escapar(libro.titulo)}</text></docTitle></head>
<navMap>{''.join(ncx_points)}</navMap>
</ncx>"""

    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>',
    ]
    spine = []
    for item_id, href, _ in items:
        manifest.append(
            f'<item id="{_escapar_attr(item_id)}" href="{_escapar_attr(href)}" media-type="application/xhtml+xml"/>'
        )
        spine.append(f'<itemref idref="{_escapar_attr(item_id)}"/>')

    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="es">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{_escapar(identificador)}</dc:identifier>
<dc:title>{_escapar(libro.titulo)}</dc:title>
<meta property="dcterms:modified">{date.today().isoformat()}T00:00:00Z</meta>
<dc:language>{_escapar(libro.idioma)}</dc:language>
<dc:creator>{_escapar(libro.autor)}</dc:creator>
<dc:publisher>{_escapar(ficha.get('editorial', 'Taller Editorial'))}</dc:publisher>
<dc:description>{_escapar(ficha.get('descripcion', ''))}</dc:description>
<dc:rights>{_escapar(ficha.get('licencia', 'CC BY-NC-SA 4.0'))}</dc:rights>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
</metadata>
<manifest>{''.join(manifest)}</manifest>
<spine toc="ncx">{''.join(spine)}</spine>
</package>"""

    with zipfile.ZipFile(destino, "w") as zf:
        zf.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", CONTAINER_XML, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/package.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/toc.ncx", ncx, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/style.css", CSS_EPUB, compress_type=zipfile.ZIP_DEFLATED)
        for key, cuerpo in capitulos_xhtml.items():
            titulo = next((t for i, _, t in items if i == key), key)
            zf.writestr(
                f"OEBPS/{key}.xhtml",
                html_a_xhtml(cuerpo, titulo, libro.idioma),
                compress_type=zipfile.ZIP_DEFLATED,
            )

    return {
        "tipo": "epub",
        "ruta": str(destino),
        "bytes": destino.stat().st_size,
        "elementos": len(capitulos_xhtml) + 4,
    }
