"""Generador de PDF en Python puro (sin dependencias).

Produce PDF 1.4 con fuentes base (Helvetica/Times/Courier) y codificación
WinAnsi, suficiente para libros en español con acentos, números y símbolos
habituales. Incluye medidor de anchos para poder justificar y partir líneas.
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass, field
from typing import Any

# --------------------------------------------------------------------------- anchos

_HELVETICA = {
    32: 278, 33: 278, 34: 355, 35: 556, 36: 556, 37: 889, 38: 667, 39: 191, 40: 333,
    41: 333, 42: 389, 43: 584, 44: 278, 45: 333, 46: 278, 47: 278, 48: 556, 49: 556,
    50: 556, 51: 556, 52: 556, 53: 556, 54: 556, 55: 556, 56: 556, 57: 556, 58: 278,
    59: 278, 60: 584, 61: 584, 62: 584, 63: 556, 64: 1015, 65: 667, 66: 667, 67: 722,
    68: 722, 69: 667, 70: 611, 71: 778, 72: 722, 73: 278, 74: 500, 75: 667, 76: 556,
    77: 833, 78: 722, 79: 778, 80: 667, 81: 778, 82: 722, 83: 667, 84: 611, 85: 722,
    86: 667, 87: 944, 88: 667, 89: 667, 90: 611, 91: 278, 92: 278, 93: 278, 94: 469,
    95: 556, 96: 333, 97: 556, 98: 556, 99: 500, 100: 556, 101: 556, 102: 278, 103: 556,
    104: 556, 105: 222, 106: 222, 107: 500, 108: 222, 109: 833, 110: 556, 111: 556,
    112: 556, 113: 556, 114: 333, 115: 500, 116: 278, 117: 556, 118: 500, 119: 722,
    120: 500, 121: 500, 122: 500, 123: 334, 124: 260, 125: 334, 126: 584,
}

_HELVETICA_BOLD = {
    32: 278, 33: 333, 34: 474, 35: 556, 36: 556, 37: 889, 38: 722, 39: 238, 40: 333,
    41: 333, 42: 389, 43: 584, 44: 278, 45: 333, 46: 278, 47: 278, 48: 556, 49: 556,
    50: 556, 51: 556, 52: 556, 53: 556, 54: 556, 55: 556, 56: 556, 57: 556, 58: 333,
    59: 333, 60: 584, 61: 584, 62: 584, 63: 611, 64: 975, 65: 722, 66: 722, 67: 722,
    68: 722, 69: 667, 70: 611, 71: 778, 72: 722, 73: 278, 74: 556, 75: 722, 76: 611,
    77: 833, 78: 722, 79: 778, 80: 667, 81: 778, 82: 722, 83: 667, 84: 611, 85: 722,
    86: 667, 87: 944, 88: 667, 89: 667, 90: 611, 91: 333, 92: 278, 93: 333, 94: 584,
    95: 556, 96: 333, 97: 556, 98: 611, 99: 556, 100: 611, 101: 556, 102: 333, 103: 611,
    104: 611, 105: 278, 106: 278, 107: 556, 108: 278, 109: 889, 110: 611, 111: 611,
    112: 611, 113: 611, 114: 389, 115: 556, 116: 333, 117: 611, 118: 556, 119: 778,
    120: 556, 121: 556, 122: 500, 123: 389, 124: 280, 125: 389, 126: 584,
}

_TIMES = {
    32: 250, 33: 333, 34: 408, 35: 500, 36: 500, 37: 833, 38: 778, 39: 180, 40: 333,
    41: 333, 42: 500, 43: 564, 44: 250, 45: 333, 46: 250, 47: 278, 48: 500, 49: 500,
    50: 500, 51: 500, 52: 500, 53: 500, 54: 500, 55: 500, 56: 500, 57: 500, 58: 278,
    59: 278, 60: 564, 61: 564, 62: 564, 63: 444, 64: 921, 65: 722, 66: 667, 67: 667,
    68: 722, 69: 611, 70: 556, 71: 722, 72: 722, 73: 333, 74: 389, 75: 722, 76: 611,
    77: 889, 78: 722, 79: 722, 80: 556, 81: 722, 82: 667, 83: 556, 84: 611, 85: 722,
    86: 722, 87: 944, 88: 722, 89: 722, 90: 611, 91: 333, 92: 278, 93: 333, 94: 469,
    95: 500, 96: 333, 97: 444, 98: 500, 99: 444, 100: 500, 101: 444, 102: 333, 103: 500,
    104: 500, 105: 278, 106: 278, 107: 500, 108: 278, 109: 778, 110: 500, 111: 500,
    112: 500, 113: 500, 114: 333, 115: 389, 116: 278, 117: 500, 118: 500, 119: 722,
    120: 500, 121: 500, 122: 444, 123: 480, 124: 200, 125: 480, 126: 541,
}

_TIMES_BOLD = {
    32: 250, 33: 333, 34: 555, 35: 500, 36: 500, 37: 1000, 38: 833, 39: 278, 40: 333,
    41: 333, 42: 500, 43: 570, 44: 250, 45: 333, 46: 250, 47: 278, 48: 500, 49: 500,
    50: 500, 51: 500, 52: 500, 53: 500, 54: 500, 55: 500, 56: 500, 57: 500, 58: 333,
    59: 333, 60: 570, 61: 570, 62: 570, 63: 500, 64: 930, 65: 722, 66: 667, 67: 722,
    68: 722, 69: 667, 70: 611, 71: 778, 72: 778, 73: 389, 74: 500, 75: 778, 76: 667,
    77: 944, 78: 722, 79: 778, 80: 611, 81: 778, 82: 722, 83: 556, 84: 667, 85: 722,
    86: 722, 87: 1000, 88: 722, 89: 722, 90: 667, 91: 333, 92: 278, 93: 333, 94: 581,
    95: 500, 96: 333, 97: 500, 98: 556, 99: 444, 100: 556, 101: 444, 102: 333, 103: 500,
    104: 556, 105: 278, 106: 333, 107: 556, 108: 278, 109: 833, 110: 556, 111: 500,
    112: 556, 113: 556, 114: 444, 115: 389, 116: 333, 117: 556, 118: 500, 119: 722,
    120: 500, 121: 500, 122: 444, 123: 394, 124: 220, 125: 394, 126: 520,
}

_COURIER = {code: 600 for code in range(32, 127)}

# Letras acentuadas y símbolos → glifo base equivalente en ancho.
_ACCENT_MAP = {
    "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n", "ç": "c",
    "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U", "Ñ": "N", "Ç": "C",
    "¿": "?", "¡": "!", "“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-",
    "…": ".", "•": "*", "€": "E", "£": "L", "°": "o", "™": "T", "→": "-", "×": "x",
}

FONTS: dict[str, dict[str, Any]] = {
    "F1": {"name": "Helvetica", "base": "Helvetica", "widths": _HELVETICA},
    "F2": {"name": "Helvetica-Bold", "base": "Helvetica-Bold", "widths": _HELVETICA_BOLD},
    "F3": {"name": "Helvetica-Oblique", "base": "Helvetica-Oblique", "widths": _HELVETICA},
    "F4": {"name": "Times-Roman", "base": "Times-Roman", "widths": _TIMES},
    "F5": {"name": "Times-Bold", "base": "Times-Bold", "widths": _TIMES_BOLD},
    "F6": {"name": "Courier", "base": "Courier", "widths": _COURIER},
    "F7": {"name": "Courier-Bold", "base": "Courier-Bold", "widths": _COURIER},
}


def _char_width(font: str, ch: str) -> int:
    widths = FONTS[font]["widths"]
    code = ord(ch)
    if code in widths:
        return widths[code]
    base = _ACCENT_MAP.get(ch)
    if base and ord(base) in widths:
        return widths[ord(base)]
    return widths[ord("n")] if ord("n") in widths else 500


def text_width(text: str, font: str, size: float) -> float:
    total = sum(_char_width(font, ch) for ch in text)
    return total * size / 1000.0


def wrap_text(text: str, font: str, size: float, max_width: float) -> list[str]:
    """Parte un texto en líneas que caben en ``max_width``."""
    if max_width <= 0:
        return [text]
    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if text_width(candidate, font, size) <= max_width or not current:
                if text_width(candidate, font, size) > max_width and not current:
                    # palabra suelta más larga que la caja: corte duro
                    chunk = ""
                    for ch in word:
                        if text_width(chunk + ch, font, size) > max_width and chunk:
                            lines.append(chunk)
                            chunk = ch
                        else:
                            chunk += ch
                    current = chunk
                    continue
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


# Símbolos que no existen en WinAnsi pero tienen una traducción ASCII clara.
# Se traducen al escribir, para que un diagrama sencillo no bloquee el PDF.
TRADUCCIONES = {
    "→": "->",
    "←": "<-",
    "⇒": "=>",
    "↔": "<->",
    "≤": "<=",
    "≥": ">=",
    "≠": "!=",
    "×": "x",
    "÷": "/",
    "±": "+/-",
}


def traducir_simbolos(texto: str) -> str:
    """Sustituye los símbolos con equivalente ASCII."""
    for original, traduccion in TRADUCCIONES.items():
        if original in texto:
            texto = texto.replace(original, traduccion)
    return texto


def caracteres_no_winansi(texto: str) -> list[str]:
    """Caracteres que el PDF no puede representar.

    Las fuentes base-14 usan la codificación WinAnsi (cp1252). Un ideograma, un
    emoji o un símbolo matemático se perderían al escribir el PDF, así que hay
    que avisar antes, no después. Los símbolos con traducción ASCII (las
    flechas, por ejemplo) no se listan: se traducen al escribir.
    """
    problemas: list[str] = []
    vistos: set[str] = set()
    for caracter in texto:
        if caracter in vistos or caracter in TRADUCCIONES:
            continue
        try:
            caracter.encode("cp1252")
        except UnicodeEncodeError:
            vistos.add(caracter)
            problemas.append(f"{caracter!r} (U+{ord(caracter):04X})")
    return problemas


def _escape_pdf_text(text: str) -> bytes:
    encoded = traducir_simbolos(text).encode("cp1252", errors="replace")
    out = bytearray()
    for byte in encoded:
        if byte in (0x28, 0x29, 0x5C):
            out.append(0x5C)
        out.append(byte)
    return bytes(out)


@dataclass
class Canvas:
    """Acumulador de operadores de dibujo para una página."""

    width: float
    height: float
    ops: list[str] = field(default_factory=list)
    fonts_used: set[str] = field(default_factory=set)

    def text(
        self,
        x: float,
        y: float,
        value: str,
        font: str = "F1",
        size: float = 11,
        color: tuple[float, float, float] = (0, 0, 0),
    ) -> None:
        if not value:
            return
        r, g, b = color
        self.fonts_used.add(font)
        escaped = _escape_pdf_text(value)
        self.ops.append(
            f"BT {r:.3f} {g:.3f} {b:.3f} rg /{font} {size:.2f} Tf "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm ({escaped.decode('latin-1')}) Tj ET"
        )

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        width: float = 0.6,
        color: tuple[float, float, float] = (0.6, 0.6, 0.6),
    ) -> None:
        r, g, b = color
        self.ops.append(
            f"{r:.3f} {g:.3f} {b:.3f} RG {width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S"
        )

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        width: float = 0.6,
    ) -> None:
        if fill:
            r, g, b = fill
            self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")
        if stroke:
            r, g, b = stroke
            self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} RG {width:.2f} w")
        op = "B" if (fill and stroke) else ("f" if fill else "S")
        self.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re {op}")

    def stream(self) -> bytes:
        return ("\n".join(self.ops) + "\n").encode("latin-1", errors="replace")


class PDFDocument:
    """Documento PDF con páginas A4 o 6x9 (medidas en puntos)."""

    def __init__(self, title: str = "Documento", author: str = "", page_size: str = "A4") -> None:
        sizes = {"A4": (595.28, 841.89), "6x9": (432.0, 648.0), "LETTER": (612.0, 792.0)}
        self.page_width, self.page_height = sizes.get(page_size.upper(), sizes["A4"])
        self.title = title
        self.author = author
        self.pages: list[bytes] = []
        self.fonts_used: set[str] = {"F1"}

    @property
    def page_count(self) -> int:
        return len(self.pages)

    def add_page(self, canvas: Canvas) -> int:
        self.pages.append(canvas.stream())
        self.fonts_used |= canvas.fonts_used
        return len(self.pages) - 1

    def build(self) -> bytes:
        objects: list[bytes] = []

        def add(obj: bytes) -> int:
            objects.append(obj)
            return len(objects)

        # 1 Catalog, 2 Pages; las páginas empiezan en 3.
        catalog_id = add(b"")   # 1
        pages_id = add(b"")     # 2
        font_ids: dict[str, int] = {}
        for code in sorted(self.fonts_used):
            name = FONTS[code]["name"]
            font_ids[code] = add(
                f"<< /Type /Font /Subtype /Type1 /BaseFont /{name} /Encoding /WinAnsiEncoding >>".encode(
                    "latin-1"
                )
            )

        page_ids: list[int] = []
        for content in self.pages:
            compressed = zlib.compress(content)
            stream_id = add(
                b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(compressed)
                + compressed
                + b"\nendstream"
            )
            resources = " ".join(
                f"/{code} {font_ids[code]} 0 R" for code in sorted(self.fonts_used)
            )
            page_id = add(
                (
                    f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 "
                    f"{self.page_width:.2f} {self.page_height:.2f}] /Resources << /Font << "
                    f"{resources} >> >> /Contents {stream_id} 0 R >>"
                ).encode("latin-1")
            )
            page_ids.append(page_id)

        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        objects[pages_id - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode(
            "latin-1"
        )
        objects[catalog_id - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1")

        info_id = add(
            (
                f"<< /Title ({self.title.encode('cp1252', errors='replace').decode('latin-1')}) "
                f"/Author ({self.author.encode('cp1252', errors='replace').decode('latin-1')}) "
                f"/Producer (Taller Editorial) >>"
            ).encode("latin-1")
        )
        objects[catalog_id - 1] = (
            f"<< /Type /Catalog /Pages {pages_id} 0 R /PageLayout /OneColumn >>"
        ).encode("latin-1")

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for index, obj in enumerate(objects, start=1):
            offsets.append(len(out))
            out += f"{index} 0 obj\n".encode("latin-1") + obj + b"\nendobj\n"

        xref_pos = len(out)
        out += f"xref\n0 {len(objects) + 1}\n".encode("latin-1")
        out += b"0000000000 65535 f \n"
        for offset in offsets[1:]:
            out += f"{offset:010d} 00000 n \n".encode("latin-1")
        out += (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R /Info {info_id} 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
        return bytes(out)
