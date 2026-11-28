"""Integración con Git: cada libro es un repositorio con su propio historial."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


class GitError(RuntimeError):
    pass


def _run(repo: Path, args: list[str], check: bool = True) -> str:
    proceso = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proceso.returncode != 0:
        raise GitError(f"git {' '.join(args)}: {proceso.stderr.strip() or proceso.stdout.strip()}")
    return proceso.stdout.strip()


def es_repo(repo: Path) -> bool:
    return (Path(repo) / ".git").exists()


def init_repo(repo: Path, nombre: str = "libro") -> bool:
    repo = Path(repo)
    repo.mkdir(parents=True, exist_ok=True)
    if es_repo(repo):
        return False
    _run(repo, ["init", "-q"])
    _run(repo, ["config", "user.name", "Taller Editorial"])
    _run(repo, ["config", "user.email", "editorial@taller.local"])
    _run(repo, ["config", "commit.gpgsign", "false"])
    (repo / ".gitignore").write_text(
        "export/\n*.sqlite3\n__pycache__/\n", encoding="utf-8"
    )
    _run(repo, ["add", "-A"])
    _run(repo, ["commit", "-q", "-m", f"Inicializa proyecto: {nombre}"])
    return True


def commit(repo: Path, mensaje: str, add_all: bool = True) -> str:
    repo = Path(repo)
    if not es_repo(repo):
        init_repo(repo)
    if add_all:
        _run(repo, ["add", "-A"])
    estado = _run(repo, ["status", "--porcelain"])
    if not estado:
        return "sin cambios"
    _run(repo, ["commit", "-q", "-m", mensaje])
    return _run(repo, ["rev-parse", "--short", "HEAD"])


def log(repo: Path, limite: int = 20) -> list[dict[str, str]]:
    if not es_repo(repo):
        return []
    salida = _run(repo, ["log", f"-{limite}", "--pretty=format:%h|%an|%ad|%s", "--date=short"], check=False)
    entradas = []
    for linea in salida.splitlines():
        if not linea.strip():
            continue
        partes = linea.split("|", 3)
        if len(partes) == 4:
            entradas.append(
                {"hash": partes[0], "autor": partes[1], "fecha": partes[2], "mensaje": partes[3]}
            )
    return entradas


def diff_estadisticas(repo: Path) -> dict[str, Any]:
    if not es_repo(repo):
        return {"archivos": 0, "lineas_anadidas": 0, "lineas_eliminadas": 0}
    salida = _run(repo, ["diff", "--numstat"], check=False)
    anadidas = eliminadas = archivos = 0
    for linea in salida.splitlines():
        partes = linea.split("\t")
        if len(partes) >= 3:
            archivos += 1
            try:
                anadidas += int(partes[0])
                eliminadas += int(partes[1])
            except ValueError:
                pass
    return {"archivos": archivos, "lineas_anadidas": anadidas, "lineas_eliminadas": eliminadas}


def diff_texto(repo: Path, archivo: str | None = None, max_caracteres: int = 40000) -> str:
    if not es_repo(repo):
        return ""
    args = ["diff"]
    if archivo:
        args += ["--", archivo]
    salida = _run(repo, args, check=False)
    if len(salida) > max_caracteres:
        salida = salida[:max_caracteres] + "\n... (diff recortado)"
    return salida


def branches(repo: Path) -> list[str]:
    if not es_repo(repo):
        return []
    salida = _run(repo, ["branch", "--format=%(refname:short)"], check=False)
    return [b for b in salida.splitlines() if b.strip()]


def crear_rama(repo: Path, nombre: str) -> None:
    _run(Path(repo), ["checkout", "-q", "-b", nombre])


def checkout(repo: Path, nombre: str) -> None:
    _run(Path(repo), ["checkout", "-q", nombre])


def tag(repo: Path, nombre: str, mensaje: str = "") -> str:
    args = ["tag", "-a", nombre, "-m", mensaje or nombre]
    _run(Path(repo), args)
    return nombre


def tags(repo: Path) -> list[str]:
    if not es_repo(repo):
        return []
    salida = _run(repo, ["tag", "--list"], check=False)
    return [t for t in salida.splitlines() if t.strip()]


def remoto(repo: Path) -> dict[str, str]:
    if not es_repo(repo):
        return {}
    salida = _run(repo, ["remote", "-v"], check=False)
    remotos: dict[str, str] = {}
    for linea in salida.splitlines():
        partes = linea.split()
        if len(partes) >= 2:
            remotos[partes[0]] = partes[1]
    return remotos
