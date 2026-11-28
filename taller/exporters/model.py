"""Modelo de libro: datos que consumen los tres exportadores."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from ..markup import blocks_to_html, parse_markdown
from ..project import Project


class ErrorExportador(RuntimeError):
    """El contenido no se puede exportar a ese formato."""


@dataclass
class SeccionLibro:
    titulo: str
    html: str
    nivel: int = 1
    ancla: str = ""
    capitulo_id: str = ""
    indice: int = 0


@dataclass
class Libro:
    ficha: dict[str, Any]
    capitulos: list[dict[str, Any]] = field(default_factory=list)
    glosario_html: str = ""
    glosario_md: str = ""
    labs_html: str = ""
    labs_md: str = ""
    anexos_html: str = ""
    anexos_md: str = ""
    fuentes_md: str = ""
    fuentes: list[dict[str, Any]] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)

    @property
    def titulo(self) -> str:
        return self.ficha.get("titulo", "Libro sin título")

    @property
    def subtitulo(self) -> str:
        return self.ficha.get("subtitulo", "")

    @property
    def autor(self) -> str:
        return self.ficha.get("autor", "Taller Editorial")

    @property
    def idioma(self) -> str:
        return self.ficha.get("idioma", "es")

    @property
    def palabras_totales(self) -> int:
        return sum(c["palabras"] for c in self.capitulos)

    def indice_capitulos(self) -> list[dict[str, Any]]:
        return [
            {"id": c["id"], "titulo": c["titulo"], "ancla": c["ancla"], "palabras": c["palabras"]}
            for c in self.capitulos
        ]

    def secciones(self) -> list[SeccionLibro]:
        """Secciones para índice navegable (capítulos + apartados de nivel 2)."""
        secciones: list[SeccionLibro] = []
        for capitulo in self.capitulos:
            secciones.append(
                SeccionLibro(
                    titulo=capitulo["titulo"],
                    html="",
                    nivel=1,
                    ancla=capitulo["ancla"],
                    capitulo_id=capitulo["id"],
                    indice=len(secciones) + 1,
                )
            )
            for sub in capitulo.get("subsecciones", []):
                secciones.append(
                    SeccionLibro(
                        titulo=sub["titulo"],
                        html="",
                        nivel=2,
                        ancla=sub["ancla"],
                        capitulo_id=capitulo["id"],
                        indice=len(secciones) + 1,
                    )
                )
        return secciones


def _slug_ancla(texto: str, prefijo: str = "sec") -> str:
    base = re.sub(r"[^a-z0-9áéíóúüñ]+", "-", texto.lower()).strip("-")
    base = base.encode("ascii", "ignore").decode("ascii")
    return f"{prefijo}-{base}" if base else prefijo


def construir_libro(proyecto: Project, incluir_labs: bool = True) -> Libro:
    ficha = dict(proyecto.ficha())
    ficha.setdefault("titulo", proyecto.root.name)
    ficha.setdefault("autor", "Taller Editorial")
    ficha.setdefault("idioma", "es")

    capitulos: list[dict[str, Any]] = []
    for indice, capitulo in enumerate(proyecto.capitulos(), start=1):
        bloques = parse_markdown(capitulo.cuerpo)
        html = blocks_to_html(bloques)
        subsecciones = []
        for bloque in bloques:
            if bloque.get("type") == "heading" and bloque.get("level", 2) == 2:
                titulo = re.sub(r"[*_`]", "", bloque["inline"][0]["text"]) if bloque["inline"] else ""
                subsecciones.append(
                    {"titulo": titulo, "ancla": _slug_ancla(titulo, capitulo.id)}
                )
        capitulos.append(
            {
                "id": capitulo.id,
                "titulo": capitulo.titulo,
                "cuerpo": capitulo.cuerpo,
                "html": html,
                "ancla": capitulo.id,
                "estado": capitulo.estado,
                "palabras": capitulo.palabras,
                "subsecciones": subsecciones,
                "indice": indice,
            }
        )

    glosario_md = proyecto.glosario()
    glosario_html = blocks_to_html(parse_markdown(glosario_md)) if glosario_md else ""
    labs_html = ""
    labs_md = ""
    if incluir_labs:
        partes = []
        partes_md = ["# Laboratorios", ""]
        for lab in proyecto.labs():
            contenido = lab.read_text(encoding="utf-8")
            titulo = lab.stem.replace("-", " ").capitalize()
            partes.append(f'<h2 id="lab-{lab.stem}">{titulo}</h2>')
            partes.append(blocks_to_html(parse_markdown(contenido)))
            partes_md += [f"## {titulo}", "", contenido.strip(), ""]
        labs_html = "\n".join(partes)
        labs_md = "\n".join(partes_md)

    anexos_html = ""
    anexos_md = ""
    anexos = proyecto.anexos()
    if anexos:
        partes_html = []
        partes_md = ["# Anexos", ""]
        for anexo in anexos:
            contenido = anexo.read_text(encoding="utf-8")
            titulo = anexo.stem.split("-", 1)[-1].replace("-", " ").capitalize()
            partes_html.append(f'<h2 id="anexo-{anexo.stem}">{titulo}</h2>')
            partes_html.append(blocks_to_html(parse_markdown(contenido)))
            partes_md += [f"## {titulo}", "", contenido.strip(), ""]
        anexos_html = "\n".join(partes_html)
        anexos_md = "\n".join(partes_md)

    filas_fuentes = []
    partes_fuentes = ["# Fuentes consultadas", "", "| ID | Título | Editor | Fecha | Enlace | Consultada |",
                      "| --- | --- | --- | --- | --- | --- |"]
    for fuente in proyecto.fuentes():
        filas_fuentes.append(
            f"<tr><td>{fuente.get('id')}</td><td>{fuente.get('titulo')}</td>"
            f"<td>{fuente.get('editor', '')}</td><td>{fuente.get('fecha_publicacion', '')}</td>"
            f'<td><a href="{fuente.get("url", "")}">{fuente.get("url", "")}</a></td>'
            f"<td>{fuente.get('consultada', '')}</td></tr>"
        )
        partes_fuentes.append(
            f"| {fuente.get('id')} | {fuente.get('titulo')} | {fuente.get('editor', '')} | "
            f"{fuente.get('fecha_publicacion', '')} | {fuente.get('url', '')} | {fuente.get('consultada', '')} |"
        )
    fuentes_md = "\n".join(partes_fuentes) if filas_fuentes else ""

    return Libro(
        ficha=ficha,
        capitulos=capitulos,
        glosario_html=glosario_html,
        glosario_md=glosario_md,
        labs_html=labs_html,
        labs_md=labs_md,
        anexos_html=anexos_html,
        anexos_md=anexos_md,
        fuentes_md=fuentes_md,
        fuentes=proyecto.fuentes(),
        advertencias=list(ficha.get("advertencias", [])),
    )
