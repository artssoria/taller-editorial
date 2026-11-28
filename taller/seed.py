"""Instalación de material semilla: 6 fichas temáticas y el libro piloto.

Las fichas son proyectos "en preparación": tienen temario y fuentes sugeridas,
listos para generar capítulos con IA. El libro piloto viene completo.
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from . import gitutil
from .project import Project
from .util import ensure_dir, now_iso, read_json, write_json

RAIZ_SEED = Path(__file__).resolve().parent.parent / "seed_data"


def _copiar_arbol(origen: Path, destino: Path) -> None:
    ensure_dir(destino)
    for item in origen.iterdir():
        destino_item = destino / item.name
        if item.is_dir():
            _copiar_arbol(item, destino_item)
        else:
            shutil.copy2(item, destino_item)


def listar_fichas() -> list[dict[str, Any]]:
    carpeta = RAIZ_SEED / "fichas"
    if not carpeta.exists():
        return []
    salida = []
    for archivo in sorted(carpeta.glob("*.json")):
        ficha = read_json(archivo, {}) or {}
        salida.append(ficha)
    return salida


def instalar_ficha(home: Any, ficha: dict[str, Any]) -> Project:
    """Crea un proyecto en blanco a partir de una ficha temática."""
    from .pipeline import crear_proyecto

    proyecto = crear_proyecto(home, ficha)
    if ficha.get("temario"):
        proyecto.guardar_temario({"modulos": ficha["temario"], "generado": now_iso(), "origen": "semilla"})
    if ficha.get("fuentes_sugeridas"):
        fuentes = []
        for indice, sugerencia in enumerate(ficha["fuentes_sugeridas"], start=1):
            fuentes.append(
                {
                    "id": f"S-{indice:03d}",
                    "titulo": sugerencia.get("titulo", ""),
                    "url": sugerencia.get("url", ""),
                    "editor": sugerencia.get("editor", ""),
                    "fecha_publicacion": sugerina_fecha(sugerencia),
                    "tipo": sugerencia.get("tipo", "web"),
                    "notas": sugerencia.get("notas", ""),
                    "claims": [],
                    "consultada": now_iso()[:10],
                    "estado": "sin_consultar",
                }
            )
        proyecto.guardar_fuentes(fuentes)
    gitutil.commit(proyecto.root, f"Importa ficha temática: {ficha.get('titulo')}")
    return proyecto


def sugerina_fecha(sugerencia: dict[str, Any]) -> str:
    return sugerencia.get("fecha_publicacion", "")


def instalar_libro_piloto(home: Any, slug: str = "ia-agentica") -> Project:
    """Copia el libro piloto completo al área de trabajo."""
    origen = RAIZ_SEED / "libros" / slug
    if not origen.exists():
        raise FileNotFoundError(f"No existe el libro semilla: {origen}")
    destino = Path(home) / "proyectos" / slug
    if (destino / "ficha.json").exists():
        destino = Path(home) / "proyectos" / f"{slug}-copia"
    ensure_dir(destino)
    _copiar_arbol(origen, destino)
    proyecto = Project(destino)
    gitutil.init_repo(destino, proyecto.ficha().get("titulo", slug))
    # El piloto viene ya revisado: se marca como aprobado para que se pueda
    # exportar sin tener que aprobar diez capítulos a mano.
    for capitulo in proyecto.capitulos():
        proyecto.set_capitulo_estado(
            capitulo.id, "aprobado", nota="Libro piloto revisado", autor="Taller Editorial"
        )
    gitutil.commit(destino, "Importa libro piloto completo")
    return proyecto


def instalar_demo(home: Any) -> str:
    """Instala el libro piloto y las seis fichas temáticas."""
    proyecto = instalar_libro_piloto(home)
    for ficha in listar_fichas():
        if ficha.get("slug") == proyecto.root.name:
            continue
        instalar_ficha(home, ficha)
    return str(proyecto.root)
