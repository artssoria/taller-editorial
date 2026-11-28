"""Línea de órdenes del detector de texto corrupto.

La lógica está en `taller/textlint.py`, que es la que usa la validación de los
proyectos. Este script permite revisarlo por separado:

    python3 tools/lint_texto.py seed_data/libros/ia-agentica
    python3 tools/lint_texto.py --severidad error ruta

Devuelve el código de salida 1 si encuentra problemas de nivel `error`.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from taller.textlint import revisar_archivo  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detecta texto corrupto en los manuscritos.")
    parser.add_argument("ruta", nargs="+", type=Path, help="archivos o carpetas")
    parser.add_argument(
        "--severidad",
        choices=["error", "aviso", "todo"],
        default="todo",
        help="nivel mínimo que se informa",
    )
    args = parser.parse_args(argv)

    archivos: list[Path] = []
    for ruta in args.ruta:
        if ruta.is_dir():
            archivos.extend(sorted(ruta.rglob("*.md")))
            archivos.extend(sorted(ruta.rglob("*.json")))
        else:
            archivos.append(ruta)

    problemas: list[dict[str, object]] = []
    for archivo in archivos:
        problemas.extend(revisar_archivo(archivo))

    orden = {"error": 0, "aviso": 1, "todo": 2}
    visibles = [p for p in problemas if orden[str(p["nivel"])] <= orden[args.severidad]]
    for problema in visibles:
        print(
            f"[{str(problema['nivel']).upper():5}] {problema['ruta']}:{problema['linea']}: "
            f"{problema['tipo']}: {problema['detalle']}"
        )

    errores = sum(1 for p in problemas if p["nivel"] == "error")
    avisos = len(problemas) - errores
    print(f"\nRevisados {len(archivos)} archivos: {errores} errores, {avisos} avisos.")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
