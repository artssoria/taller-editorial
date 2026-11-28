"""Exportadores: HTML, EPUB 3 y PDF desde un mismo libro."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..project import Project
from .epub_export import exportar_epub
from .html_export import exportar_html
from .model import ErrorExportador, Libro, construir_libro
from .pdf_export import exportar_pdf

FORMATOS = ("html", "epub", "pdf")

__all__ = [
    "ErrorExportador",
    "Libro",
    "construir_libro",
    "exportar_html",
    "exportar_epub",
    "exportar_pdf",
    "exportar_libro",
    "FORMATOS",
]


def exportar_libro(
    proyecto: Project,
    formatos: list[str] | tuple[str, ...] = FORMATOS,
    destino: Path | None = None,
    tamano_pdf: str = "A4",
) -> dict[str, Any]:
    """Exporta el libro a los formatos indicados y devuelve un resumen."""
    formatos_validos = [f for f in formatos if f in FORMATOS]
    if not formatos_validos:
        raise ValueError(f"Formatos no soportados: {formatos}")
    destino = Path(destino or (proyecto.export_dir))
    destino.mkdir(parents=True, exist_ok=True)
    libro = construir_libro(proyecto)
    slug = proyecto.root.name
    resultados: dict[str, Any] = {}
    for formato in formatos_validos:
        if formato == "html":
            resultados["html"] = exportar_html(libro, destino / "html")
        elif formato == "epub":
            resultados["epub"] = exportar_epub(libro, destino / f"{slug}.epub")
        elif formato == "pdf":
            resultados["pdf"] = exportar_pdf(libro, destino / f"{slug}.pdf", tamano_pdf)
    return {
        "proyecto": slug,
        "destino": str(destino),
        "formatos": resultados,
        "capitulos": len(libro.capitulos),
        "palabras": libro.palabras_totales,
        "fuentes": len(libro.fuentes),
    }
