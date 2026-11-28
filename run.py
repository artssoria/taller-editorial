#!/usr/bin/env python3
"""Punto de entrada de Taller Editorial.

Uso:
    python3 run.py                 # abre el panel en http://127.0.0.1:8765
    python3 run.py --puerto 9000
    python3 run.py --sin-navegador
    python3 run.py --instalar-demo # crea el libro piloto de ejemplo
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from taller.config import APP_NAME, APP_VERSION, SETTINGS  # noqa: E402
from taller.web import iniciar  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=f"{APP_NAME} {APP_VERSION}")
    parser.add_argument("--host", default=None, help="dirección de escucha (por defecto 127.0.0.1)")
    parser.add_argument("--puerto", type=int, default=None, help="puerto (por defecto 8765)")
    parser.add_argument("--sin-navegador", action="store_true", help="no abrir el navegador automáticamente")
    parser.add_argument("--lan", action="store_true", help="permitir acceso desde la red local (con aviso)")
    parser.add_argument("--instalar-demo", action="store_true", help="crear el libro piloto de ejemplo")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.lan:
        SETTINGS.allow_lan = True
        SETTINGS.host = args.host or "0.0.0.0"
    if args.puerto:
        SETTINGS.port = args.puerto
    if args.host:
        SETTINGS.host = args.host
    if args.sin_navegador:
        SETTINGS.open_browser = False

    if args.instalar_demo:
        from taller.seed import instalar_demo

        resultado = instalar_demo(SETTINGS.home)
        print(f"Demo instalada en: {resultado}")
        return 0

    servidor = iniciar(
        host=SETTINGS.host,
        port=SETTINGS.port,
        abrir=SETTINGS.open_browser and not args.sin_navegador,
    )
    host = SETTINGS.host
    mostrable = "127.0.0.1" if host in {"0.0.0.0", ""} else host
    print(f"{APP_NAME} {APP_VERSION}")
    print(f"Panel disponible en: http://{mostrable}:{SETTINGS.port}/")
    print(f"Libros y datos en:    {SETTINGS.home}")
    if SETTINGS.allow_lan:
        print("AVISO: el servidor está abierto a la red local (0.0.0.0).")
        print("      Cualquiera de la red puede leer y escribir en tus libros y en la")
        print("      configuración de proveedores. Úsalo solo en una red de confianza;")
        print("      para volver a cerrarlo, reinicia sin --lan.")
    print("Pulsa Ctrl+C para detener.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
