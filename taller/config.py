"""Configuración global y rutas de trabajo.

Todo el runtime vive fuera del repositorio de código: los libros son
proyectos independientes con su propio repositorio Git.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from .util import env_flag

APP_NAME = "Taller Editorial"
APP_SLUG = "taller-editorial"
APP_VERSION = "1.0.0"


def _default_home() -> Path:
    override = os.environ.get("TALLER_HOME")
    if override:
        return Path(override).expanduser().resolve()
    return Path.home() / "TallerEditorial"


@dataclass
class Settings:
    home: Path = field(default_factory=_default_home)
    host: str = "127.0.0.1"
    port: int = 8765
    open_browser: bool = True
    allow_lan: bool = False

    @property
    def projects_dir(self) -> Path:
        return self.home / "proyectos"

    @property
    def db_path(self) -> Path:
        return self.home / "taller.sqlite3"

    @property
    def secrets_path(self) -> Path:
        return self.home / "config" / "proveedores.json"

    @property
    def logs_dir(self) -> Path:
        return self.home / "registros"

    def ensure_dirs(self) -> None:
        for path in (self.home, self.projects_dir, self.logs_dir, self.secrets_path.parent):
            path.mkdir(parents=True, exist_ok=True)


def load_settings() -> Settings:
    settings = Settings()
    host_env = os.environ.get("TALLER_HOST")
    if host_env:
        settings.host = host_env
    port_env = os.environ.get("TALLER_PORT")
    if port_env and port_env.isdigit():
        settings.port = int(port_env)
    settings.open_browser = env_flag("TALLER_OPEN_BROWSER", default=True)
    settings.allow_lan = env_flag("TALLER_ALLOW_LAN", default=False)
    settings.ensure_dirs()
    return settings


SETTINGS = load_settings()
