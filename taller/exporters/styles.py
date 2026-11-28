"""Estilos compartidos por HTML (web y EPUB)."""
from __future__ import annotations

CSS_WEB = """
:root {
  --tinta: #1c1f24;
  --gris: #5b6472;
  --acento: #1f6feb;
  --fondo: #ffffff;
  --caja: #f6f8fa;
  --borde: #d7dee8;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  color: var(--tinta);
  background: var(--fondo);
  line-height: 1.65;
  font-size: 17px;
}
.envoltura { max-width: 900px; margin: 0 auto; padding: 24px 20px 80px; }
.portada { border-bottom: 3px solid var(--acento); margin-bottom: 28px; padding-bottom: 18px; }
.portada h1 { font-size: 2.1rem; line-height: 1.2; margin: 0 0 8px; }
.portada .subtitulo { font-size: 1.15rem; color: var(--gris); margin: 0 0 12px; }
.portada .meta { color: var(--gris); font-size: .95rem; }
nav.indice { background: var(--caja); border: 1px solid var(--borde); border-radius: 8px; padding: 16px 22px; }
nav.indice h2 { margin-top: 0; font-size: 1.1rem; }
nav.indice ol { margin: 0; padding-left: 22px; }
nav.indice li { margin: 4px 0; }
h2 { font-size: 1.45rem; margin-top: 2em; border-bottom: 1px solid var(--borde); padding-bottom: 6px; }
h3 { font-size: 1.18rem; margin-top: 1.6em; }
h4 { font-size: 1.03rem; margin-top: 1.4em; color: var(--gris); }
p { margin: .8em 0; }
ul, ol { padding-left: 1.4em; }
li { margin: .35em 0; }
code { background: var(--caja); padding: 1px 5px; border-radius: 4px; font-family: "Cascadia Mono", Consolas, monospace; font-size: .92em; }
pre.code { background: var(--caja); border: 1px solid var(--borde); border-radius: 8px; padding: 12px 14px; overflow-x: auto; }
pre.code code { background: none; padding: 0; }
blockquote { margin: 1em 0; padding: 10px 16px; border-left: 4px solid var(--acento); background: var(--caja); color: #354052; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: .95rem; }
th, td { border: 1px solid var(--borde); padding: 8px 10px; text-align: left; vertical-align: top; }
th { background: var(--caja); }
.termino { font-weight: 600; color: #0f3f76; }
.advertencia { border: 2px solid #d97706; background: #fff7ed; padding: 12px 16px; border-radius: 8px; margin: 1em 0; }
.aviso { border-left: 4px solid #d97706; background: #fff7ed; padding: 8px 14px; margin: 1em 0; }
.pie { color: var(--gris); font-size: .88rem; margin-top: 48px; border-top: 1px solid var(--borde); padding-top: 12px; }
.salto-pagina { break-after: page; page-break-after: always; height: 0; }
button, .boton { background: var(--acento); color: #fff; border: 0; border-radius: 6px; padding: 8px 14px; font-size: .95rem; cursor: pointer; }
button.secundario { background: var(--gris); }
@media print {
  body { font-size: 11pt; }
  .envoltura { max-width: none; padding: 0; }
  h2 { break-after: avoid; }
  pre.code, table, blockquote { break-inside: avoid; }
}
"""

CSS_EPUB = """
body { font-family: serif; line-height: 1.5; margin: 5%; }
h1 { font-size: 1.6em; margin-top: 1.5em; }
h2 { font-size: 1.3em; margin-top: 1.3em; }
h3 { font-size: 1.1em; }
code { font-family: monospace; background: #f2f2f2; padding: 0 3px; }
pre { background: #f2f2f2; padding: .6em; white-space: pre-wrap; font-family: monospace; font-size: .85em; }
table { border-collapse: collapse; width: 100%; font-size: .85em; }
th, td { border: 1px solid #999; padding: .3em .4em; text-align: left; }
blockquote { margin: 1em 0; padding-left: 1em; border-left: 3px solid #999; font-style: italic; }
.termino { font-weight: bold; }
.advertencia { border: 2px solid #a60; padding: .5em; }
table.oficial { font-size: .85em; }
"""
