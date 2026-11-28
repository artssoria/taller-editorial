"""Modelo de proyecto editorial (un libro = un proyecto con su repo Git)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .util import ensure_dir, now_iso, read_json, read_text, slugify, write_json, write_text

ESTADOS = ("borrador", "en_revision", "cambios_requeridos", "aprobado", "maquetado", "publicado")
ESTADOS_VALIDOS = tuple(ESTADOS)

BOOK_KINDS = ("conceptual", "procedural", "lenguaje", "mixto")

FICHAS_DIRNAME = "cap"
GLOSARIO_FILE = "glosario.md"
LABS_DIRNAME = "labs"
ANEXOS_DIRNAME = "anexos"
EXPORT_DIRNAME = "export"
FUENTES_FILE = "fuentes.json"
TEMA_JSON = "temario.json"
FICHA_FILE = "ficha.json"
ESTADO_FILE = "estado.json"


@dataclass
class Chapter:
    """Un capítulo del libro."""

    id: str
    slug: str
    titulo: str
    ruta: Path
    meta: dict[str, Any] = field(default_factory=dict)
    cuerpo: str = ""

    @property
    def estado(self) -> str:
        estado = self.meta.get("estado", "borrador")
        return estado if estado in ESTADOS_VALIDOS else "borrador"

    @property
    def palabras(self) -> int:
        from .util import strip_markdown, word_count

        return word_count(strip_markdown(self.cuerpo))

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "slug": self.slug,
            "titulo": self.titulo,
            "estado": self.estado,
            "palabras": self.palabras,
            "meta": self.meta,
        }


class Project:
    """Acceso a los archivos de un libro."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.chapters_dir = self.root / FICHAS_DIRNAME
        self.labs_dir = self.root / LABS_DIRNAME
        self.anexos_dir = self.root / ANEXOS_DIRNAME
        self.export_dir = self.root / EXPORT_DIRNAME
        self.fuentes_dir = self.root / "fuentes"

    # ------------------------------------------------------------------ rutas
    @property
    def ficha_path(self) -> Path:
        return self.root / FICHA_FILE

    @property
    def temario_path(self) -> Path:
        return self.root / TEMA_JSON

    @property
    def fuentes_path(self) -> Path:
        return self.root / FUENTES_FILE

    @property
    def estado_path(self) -> Path:
        return self.root / ESTADO_FILE

    @property
    def glosario_path(self) -> Path:
        return self.root / GLOSARIO_FILE

    def existe(self) -> bool:
        return self.ficha_path.exists()

    # ------------------------------------------------------------------ ficha
    def ficha(self) -> dict[str, Any]:
        return read_json(self.ficha_path, {}) or {}

    def guardar_ficha(self, data: dict[str, Any]) -> None:
        write_json(self.ficha_path, data)

    def temario(self) -> dict[str, Any]:
        return read_json(self.temario_path, {}) or {}

    def guardar_temario(self, data: dict[str, Any]) -> None:
        write_json(self.temario_path, data)

    # ------------------------------------------------------------------ estado
    def estado(self) -> dict[str, Any]:
        return read_json(self.estado_path, {"capitulos": {}, "actualizado": None}) or {
            "capitulos": {},
            "actualizado": None,
        }

    def guardar_estado(self, data: dict[str, Any]) -> None:
        data["actualizado"] = now_iso()
        write_json(self.estado_path, data)

    def set_capitulo_estado(self, capitulo_id: str, estado: str, nota: str = "", autor: str = "editor") -> None:
        """Cambia el estado editorial de un capítulo.

        El estado vive en el front matter del propio capítulo (así que el
        archivo es autosuficiente) y el historial de revisiones queda en
        `estado.json`.
        """
        if estado not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido: {estado}")
        data = self.estado()
        cap = data.setdefault("capitulos", {}).setdefault(capitulo_id, {"historial": []})
        cap["estado"] = estado
        cap["historial"].append(
            {"fecha": now_iso(), "estado": estado, "nota": nota, "autor": autor}
        )
        self.guardar_estado(data)
        capitulo = self.capitulo(capitulo_id)
        if capitulo is not None:
            self._escribir_frontmatter(capitulo, estado)

    def _escribir_frontmatter(self, capitulo: Chapter, estado: str) -> None:
        """Actualiza el estado en el archivo del capítulo sin renombrarlo."""
        meta = dict(capitulo.meta)
        meta["id"] = capitulo.id
        meta["titulo"] = capitulo.titulo
        meta["estado"] = estado
        meta["actualizado"] = now_iso()
        cabecera = "---\n" + json.dumps(meta, ensure_ascii=False, indent=2) + "\n---"
        cuerpo = capitulo.cuerpo.lstrip("\n")
        write_text(capitulo.ruta, f"{cabecera}\n\n{cuerpo.strip()}\n")

    # ------------------------------------------------------------------ capítulos
    def capitulos(self) -> list[Chapter]:
        if not self.chapters_dir.exists():
            return []
        capitulos: list[Chapter] = []
        for path in sorted(self.chapters_dir.glob("*.md")):
            capitulos.append(self._leer_capitulo(path))
        return capitulos

    def capitulo(self, capitulo_id: str) -> Chapter | None:
        for cap in self.capitulos():
            if cap.id == capitulo_id:
                return cap
        return None

    def _leer_capitulo(self, path: Path) -> Chapter:
        raw = read_text(path)
        meta: dict[str, Any] = {}
        cuerpo = raw
        if raw.startswith("---"):
            fin = raw.find("\n---", 3)
            if fin != -1:
                try:
                    meta = json.loads(raw[3:fin].strip() or "{}")
                except json.JSONDecodeError:
                    # No era una cabecera: es una línea horizontal del texto y el
                    # capítulo entero es el cuerpo.
                    meta = {}
                else:
                    cuerpo = raw[fin + 4 :].lstrip("\n")
        match = re.match(r"^#\s+(.*)$", cuerpo.strip(), flags=re.MULTILINE)
        titulo = meta.get("titulo") or (match.group(1).strip() if match else path.stem)
        capitulo_id = meta.get("id") or path.stem.split("-")[0]
        return Chapter(
            id=str(capitulo_id),
            slug=path.stem,
            titulo=titulo,
            ruta=path,
            meta=meta,
            cuerpo=cuerpo,
        )

    def guardar_capitulo(self, capitulo_id: str, titulo: str, cuerpo: str, extra: dict[str, Any] | None = None) -> Chapter:
        ensure_dir(self.chapters_dir)
        slug = slugify(titulo, fallback=f"capitulo-{capitulo_id}")
        path = self.chapters_dir / f"{capitulo_id}-{slug}.md"
        meta: dict[str, Any] = {
            "id": capitulo_id,
            "titulo": titulo,
            "estado": "borrador",
            "actualizado": now_iso(),
        }
        meta.update(extra or {})
        # Un contenido recién escrito necesita revisión: el estado anterior no
        # sobrevive a la edición. Quien lo necesite lo cambia después con
        # `set_capitulo_estado`.
        meta["estado"] = "borrador"
        cabecera = "---\n" + json.dumps(meta, ensure_ascii=False, indent=2) + "\n---"
        write_text(path, f"{cabecera}\n\n{cuerpo.strip()}\n")
        # Si cambió el título, se elimina el archivo con el slug anterior.
        for otro in self.chapters_dir.glob(f"{capitulo_id}-*.md"):
            if otro != path:
                otro.unlink()
        return self._leer_capitulo(path)

    def eliminar_capitulo(self, capitulo_id: str) -> bool:
        for cap in self.capitulos():
            if cap.id == capitulo_id:
                cap.ruta.unlink(missing_ok=True)
                estado = self.estado()
                estado.get("capitulos", {}).pop(capitulo_id, None)
                self.guardar_estado(estado)
                return True
        return False

    # ------------------------------------------------------------------ fuentes
    def fuentes(self) -> list[dict[str, Any]]:
        data = read_json(self.fuentes_path, {"fuentes": []}) or {"fuentes": []}
        return data.get("fuentes", [])

    def guardar_fuentes(self, fuentes: list[dict[str, Any]]) -> None:
        write_json(self.fuentes_path, {"fuentes": fuentes, "actualizado": now_iso()})

    def fuente(self, fuente_id: str) -> dict[str, Any] | None:
        for fuente in self.fuentes():
            if fuente.get("id", "").upper() == fuente_id.upper():
                return fuente
        return None

    # ------------------------------------------------------------------ glosario/labs
    def glosario(self) -> str:
        return read_text(self.glosario_path, "")

    def guardar_glosario(self, texto: str) -> None:
        write_text(self.glosario_path, texto)

    def labs(self) -> list[Path]:
        if not self.labs_dir.exists():
            return []
        return sorted(self.labs_dir.glob("*.md"))

    def lab(self, nombre: str) -> str:
        return read_text(self.labs_dir / nombre, "")

    def anexos(self) -> list[Path]:
        if not self.anexos_dir.exists():
            return []
        return sorted(self.anexos_dir.glob("*.md"))

    def anexo(self, nombre: str) -> str:
        return read_text(self.anexos_dir / nombre, "")

    # ------------------------------------------------------------------ resumen
    def resumen(self) -> dict[str, Any]:
        ficha = self.ficha()
        capitulos = self.capitulos()
        palabras = sum(c.palabras for c in capitulos)
        return {
            "slug": self.root.name,
            "titulo": ficha.get("titulo", self.root.name),
            "subtitulo": ficha.get("subtitulo", ""),
            "tipo": ficha.get("tipo", "mixto"),
            "estado": ficha.get("estado", "en_preparacion"),
            "capitulos": len(capitulos),
            "palabras": palabras,
            "fuentes": len(self.fuentes()),
            "aprobados": sum(1 for c in capitulos if c.estado == "aprobado"),
            "por_estado": {
                estado_nombre: sum(1 for c in capitulos if c.estado == estado_nombre)
                for estado_nombre in ESTADOS
            },
            "capitulos_detalle": [c.to_dict() for c in capitulos],
            "ruta": str(self.root),
        }
