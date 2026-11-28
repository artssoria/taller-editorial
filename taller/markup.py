"""Parser y renderizador Markdown mínimo (sin dependencias externas).

Convierte Markdown a un AST de bloques que consumen los exportadores
HTML, EPUB y PDF, de modo que los tres formatos salen de una única
interpretación del contenido.
"""
from __future__ import annotations

import html as html_mod
import re
from typing import Any, Iterable

# --------------------------------------------------------------------------- inline


def _parse_inline(text: str) -> list[dict[str, Any]]:
    """Convierte texto con marcado inline a una lista de nodos."""
    nodes: list[dict[str, Any]] = []
    pattern = re.compile(
        r"(!?\[(?P<label>[^\]]*)\]\((?P<href>[^)\s]+)(?:\s+\"[^\"]*\")?\))"
        r"|(`(?P<code>[^`]+)`)"
        r"|(\*\*(?P<bold>[^*]+)\*\*)"
        r"|(__(?P<bold2>[^_]+)__)"
        r"|(\*(?P<italic>[^*\n]+)\*)"
        r"|(~~(?P<strike>[^~]+)~~)"
        r"|(\[\[(?P<term>[^\]]+)\]\])",
        re.UNICODE,
    )
    pos = 0
    for match in pattern.finditer(text):
        if match.start() > pos:
            nodes.append({"t": "text", "text": text[pos : match.start()]})
        if match.group("label") is not None:
            label = match.group("label")
            href = match.group("href")
            if match.group(0).startswith("!"):
                nodes.append({"t": "image", "text": label, "href": href})
            else:
                nodes.append({"t": "link", "text": label, "href": href})
        elif match.group("code") is not None:
            nodes.append({"t": "code", "text": match.group("code")})
        elif match.group("bold") is not None:
            nodes.append({"t": "b", "text": match.group("bold")})
        elif match.group("bold2") is not None:
            nodes.append({"t": "b", "text": match.group("bold2")})
        elif match.group("italic") is not None:
            nodes.append({"t": "i", "text": match.group("italic")})
        elif match.group("strike") is not None:
            nodes.append({"t": "s", "text": match.group("strike")})
        elif match.group("term") is not None:
            nodes.append({"t": "term", "text": match.group("term")})
        pos = match.end()
    if pos < len(text):
        nodes.append({"t": "text", "text": text[pos:]})
    return nodes


def inline_to_text(nodes: Iterable[dict[str, Any]]) -> str:
    return "".join(node.get("text", "") for node in nodes)


def inline_to_html(nodes: Iterable[dict[str, Any]]) -> str:
    out: list[str] = []
    for node in nodes:
        kind = node.get("t")
        text = html_mod.escape(node.get("text", ""))
        if kind == "text":
            out.append(text)
        elif kind == "b":
            out.append(f"<strong>{text}</strong>")
        elif kind == "i":
            out.append(f"<em>{text}</em>")
        elif kind == "s":
            out.append(f"<del>{text}</del>")
        elif kind == "code":
            out.append(f"<code>{text}</code>")
        elif kind == "term":
            out.append(f"<span class=\"termino\">{text}</span>")
        elif kind == "link":
            href = html_mod.escape(node.get("href", ""), quote=True)
            out.append(f'<a href="{href}">{text}</a>')
        elif kind == "image":
            href = html_mod.escape(node.get("href", ""), quote=True)
            out.append(f'<img src="{href}" alt="{text}">')
    return "".join(out)


# --------------------------------------------------------------------------- bloques

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_FENCE = re.compile(r"^```([\w+-]*)\s*$")
_UL = re.compile(r"^[-*+]\s+(.*)$")
_OL = re.compile(r"^(\d+)[.)]\s+(.*)$")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def _split_table_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [cell.strip() for cell in line.split("|")]


def parse_markdown(source: str) -> list[dict[str, Any]]:
    """Devuelve la lista de bloques del documento."""
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks: list[dict[str, Any]] = []
    i = 0
    total = len(lines)

    while i < total:
        raw = lines[i]
        line = raw.rstrip()

        if not line.strip():
            i += 1
            continue

        if line.strip() == "<!-- pagebreak -->":
            blocks.append({"type": "pagebreak"})
            i += 1
            continue

        fence = _FENCE.match(line.strip())
        if fence:
            lang = fence.group(1) or ""
            i += 1
            code_lines: list[str] = []
            while i < total and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # cierre
            blocks.append({"type": "code", "lang": lang, "text": "\n".join(code_lines)})
            continue

        heading = _HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            blocks.append(
                {
                    "type": "heading",
                    "level": level,
                    "inline": _parse_inline(heading.group(2).strip()),
                }
            )
            i += 1
            continue

        if re.match(r"^\s*([-*_])\s*\1\s*\1[\s\-*_]*$", line) and len(line.strip()) >= 3:
            blocks.append({"type": "hr"})
            i += 1
            continue

        # Tabla
        if "|" in line and i + 1 < total and _TABLE_SEP.match(lines[i + 1]):
            header = _split_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < total and "|" in lines[i] and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            blocks.append(
                {
                    "type": "table",
                    "header": [_parse_inline(cell) for cell in header],
                    "rows": [[_parse_inline(cell) for cell in row] for row in rows],
                }
            )
            continue

        # Cita
        if line.lstrip().startswith(">"):
            quote_lines: list[str] = []
            while i < total and lines[i].lstrip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append({"type": "quote", "blocks": parse_markdown("\n".join(quote_lines))})
            continue

        # Listas
        if _UL.match(line) or _OL.match(line):
            ordered = bool(_OL.match(line))
            items: list[dict[str, Any]] = []
            while i < total:
                current = lines[i].rstrip()
                if not current.strip():
                    # una línea en blanco puede seguir la lista si el siguiente ítem existe
                    if i + 1 < total and (_UL.match(lines[i + 1].rstrip()) or _OL.match(lines[i + 1].rstrip())):
                        i += 1
                        continue
                    break
                m_ul = _UL.match(current)
                m_ol = _OL.match(current)
                if m_ul and not ordered:
                    items.append({"inline": _parse_inline(m_ul.group(1).strip()), "children": []})
                    i += 1
                elif m_ol and ordered:
                    items.append({"inline": _parse_inline(m_ol.group(2).strip()), "children": []})
                    i += 1
                elif current.startswith("  ") and items:
                    extra = current.strip()
                    items[-1]["children"].extend(parse_markdown(extra))
                    i += 1
                elif current.startswith("   - ") and items:
                    items[-1]["children"].extend(parse_markdown("- " + current.strip()[3:]))
                    i += 1
                else:
                    break
            blocks.append({"type": "list", "ordered": ordered, "items": items})
            continue

        # Párrafo (puede ocupar varias líneas)
        para: list[str] = []
        while i < total and lines[i].strip():
            current = lines[i].rstrip()
            if (
                _HEADING.match(current)
                or current.strip().startswith("```")
                or current.strip().startswith(">")
                or _UL.match(current)
                or _OL.match(current)
            ):
                break
            para.append(current.strip())
            i += 1
        if para:
            blocks.append({"type": "paragraph", "inline": _parse_inline(" ".join(para))})

    return blocks


def blocks_to_plain_text(blocks: Iterable[dict[str, Any]]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            out.append(inline_to_text(block["inline"]))
        elif kind == "paragraph":
            out.append(inline_to_text(block["inline"]))
        elif kind == "list":
            for item in block["items"]:
                out.append(inline_to_text(item["inline"]))
                out.extend(blocks_to_plain_text(item.get("children", [])))
        elif kind == "quote":
            out.extend(blocks_to_plain_text(block.get("blocks", [])))
        elif kind == "table":
            out.append(" ".join(inline_to_text(cell) for cell in block.get("header", [])))
            for row in block.get("rows", []):
                out.append(" ".join(inline_to_text(cell) for cell in row))
        elif kind == "code":
            out.append(block.get("text", ""))
    return "\n".join(out)


def blocks_to_html(blocks: Iterable[dict[str, Any]]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            level = min(6, max(1, block.get("level", 2)))
            out.append(f"<h{level}>{inline_to_html(block['inline'])}</h{level}>")
        elif kind == "paragraph":
            out.append(f"<p>{inline_to_html(block['inline'])}</p>")
        elif kind == "list":
            tag = "ol" if block.get("ordered") else "ul"
            items = []
            for item in block["items"]:
                inner = inline_to_html(item["inline"])
                children = block.get("children") or []
                if children:
                    inner += blocks_to_html(children)
                items.append(f"<li>{inner}</li>")
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
        elif kind == "quote":
            out.append(f"<blockquote>{blocks_to_html(block.get('blocks', []))}</blockquote>")
        elif kind == "code":
            lang = html_mod.escape(block.get("lang", ""), quote=True)
            out.append(
                f'<pre class="code"><code data-lang="{lang}">'
                f"{html_mod.escape(block.get('text', ''))}</code></pre>"
            )
        elif kind == "table":
            head = "".join(f"<th>{inline_to_html(cell)}</th>" for cell in block.get("header", []))
            rows = []
            for row in block.get("rows", []):
                cells = "".join(f"<td>{inline_to_html(cell)}</td>" for cell in row)
                rows.append(f"<tr>{cells}</tr>")
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>")
        elif kind == "hr":
            out.append("<hr>")
        elif kind == "pagebreak":
            out.append('<div class="salto-pagina" aria-hidden="true"></div>')
    return "\n".join(out)


def markdown_to_html(source: str) -> str:
    return blocks_to_html(parse_markdown(source))
