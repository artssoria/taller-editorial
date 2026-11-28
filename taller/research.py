"""Registro de fuentes y validación de citas.

Regla dura del motor: ninguna afirmación puede apoyarse en una referencia
que no exista en el registro de fuentes del proyecto. Cada fuente guardada
tiene URL, fecha de descarga y hash del archivo descargado.
"""
from __future__ import annotations

import re
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

from .util import ensure_dir, now_iso, sha256_bytes

# Una cita se escribe `[S-001]`. Se aceptan espacios alrededor del código y
# minúsculas: quien escribe a mano o copia un fragmento no debe dejar pasar una
# referencia huérfana por un detalle de formato.
CITA_RE = re.compile(r"\[\s*(S-\s*\d{3,})\s*\]", re.IGNORECASE)
USER_AGENT = "TallerEditorial/1.0 (+libro-educativo; contacto local)"

DOMINIOS_SUGERIDOS = {
    "ciberseguridad": [
        "nist.gov",
        "cisa.gov",
        "owasp.org",
        "ncsc.gov.uk",
        "nsa.gov",
        "csrc.nist.gov",
    ],
    "ia-agentica": [
        "modelcontextprotocol.io",
        "a2a-protocol.org",
        "linuxfoundation.org",
        "owasp.org",
        "ietf.org",
        "nsa.gov",
        "cisa.gov",
        "anthropic.com",
        "openai.com",
        "google.com",
    ],
    "impresoras": ["hp.com", "canon.com", "epson.com", "ifixit.com", "brother.com"],
    "ingles-tecnico": [
        "ieee.org",
        "developers.google.com",
        "dictionary.cambridge.org",
        "merriam-webster.com",
        "oecd.org",
    ],
    "edicion-ia": [
        "c2pa.org",
        "contentauthenticity.org",
        "adobe.com",
        "runwayml.com",
        "helpx.adobe.com",
    ],
    "opensource": [
        "opensource.org",
        "linuxfoundation.org",
        "huggingface.co",
        "openssf.org",
        "gnu.org",
        "kernel.org",
    ],
}


def siguiente_id(fuentes: list[dict[str, Any]]) -> str:
    numeros = []
    for fuente in fuentes:
        match = re.match(r"S-(\d+)$", str(fuente.get("id", "")))
        if match:
            numeros.append(int(match.group(1)))
    return f"S-{(max(numeros) + 1) if numeros else 1:03d}"


def descargar(url: str, timeout: int = 45) -> tuple[bytes, str, str]:
    """Descarga una URL y devuelve (contenido, content-type, fecha HTTP)."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = response.read()
            content_type = response.headers.get("Content-Type", "")
            last_modified = response.headers.get("Last-Modified", "")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} al descargar {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"No se pudo descargar {url}: {exc.reason}") from exc
    return data, content_type, last_modified


def registrar_fuente(
    proyecto_root: Path,
    fuentes: list[dict[str, Any]],
    *,
    titulo: str,
    url: str,
    editor: str = "",
    fecha_publicacion: str = "",
    tipo: str = "web",
    notas: str = "",
    claims: list[str] | None = None,
    descargar_archivo: bool = True,
) -> dict[str, Any]:
    """Añade una fuente al registro y, opcionalmente, guarda una copia local."""
    fuente_id = siguiente_id(fuentes)
    registro: dict[str, Any] = {
        "id": fuente_id,
        "titulo": titulo,
        "url": url,
        "editor": editor,
        "fecha_publicacion": fecha_publicacion,
        "tipo": tipo,
        "notas": notas,
        "claims": claims or [],
        "consultada": date.today().isoformat(),
        "registrada": now_iso(),
        "hash": "",
        "archivo": "",
        "estado": "sin_consultar",
    }
    if descargar_archivo:
        carpeta = ensure_dir(Path(proyecto_root) / "fuentes" / fuente_id)
        try:
            data, content_type, last_modified = descargar(url)
            extension = _extension(url, content_type)
            archivo = carpeta / f"fuente{extension}"
            archivo.write_bytes(data)
            registro.update(
                {
                    "hash": sha256_bytes(data),
                    "archivo": str(archivo.relative_to(proyecto_root)),
                    "estado": "descargada",
                    "content_type": content_type,
                    "ultima_modificacion": last_modified,
                }
            )
        except Exception as exc:  # noqa: BLE001 - se informa, no se rompe el flujo
            registro["estado"] = "error_descarga"
            registro["error"] = str(exc)
    fuentes.append(registro)
    return registro


def _extension(url: str, content_type: str) -> str:
    ruta = url.split("?")[0].lower()
    if ruta.endswith(".pdf"):
        return ".pdf"
    if ruta.endswith(".html") or ruta.endswith(".htm"):
        return ".html"
    if ruta.endswith(".md") or ruta.endswith(".txt"):
        return ".txt"
    if "html" in (content_type or ""):
        return ".html"
    if "pdf" in (content_type or ""):
        return ".pdf"
    if "json" in (content_type or ""):
        return ".json"
    return ".txt"


def citas_en_texto(texto: str) -> list[str]:
    """Citas del texto, normalizadas a mayúsculas y sin espacios internos."""
    return [c.upper().replace(" ", "") for c in CITA_RE.findall(texto)]


def validar_citas(texto: str, fuentes: list[dict[str, Any]]) -> dict[str, Any]:
    """Comprueba que todas las citas del texto existan en el registro."""
    validas = {str(f.get("id", "")).upper().replace(" ", "") for f in fuentes if f.get("id")}
    encontradas = citas_en_texto(texto)
    unicas = sorted(set(encontradas))
    huerfanas = [c for c in unicas if c not in validas]
    sin_usar = sorted(validas - set(unicas))
    return {
        "citas": unicas,
        "total_menciones": len(encontradas),
        "huerfanas": huerfanas,
        "fuentes_sin_citar": sin_usar,
        "ok": not huerfanas,
    }


def fuentes_para_tema(tema_slug: str) -> list[str]:
    return DOMINIOS_SUGERIDOS.get(tema_slug, [])


def comprobar_enlace(fuente: dict[str, Any], timeout: int = 20) -> dict[str, Any]:
    """Verifica que la URL siga respondiendo."""
    url = fuente.get("url", "")
    if not url:
        return {"ok": False, "detalle": "La fuente no tiene URL"}
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {"ok": response.status < 400, "codigo": response.status}
    except urllib.error.HTTPError as exc:
        if exc.code == 405:  # servidor no admite HEAD: probamos GET mínimo
            try:
                with urllib.request.urlopen(
                    urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=timeout
                ) as response:
                    return {"ok": response.status < 400, "codigo": response.status}
            except Exception as exc2:  # noqa: BLE001
                return {"ok": False, "detalle": str(exc2)}
        return {"ok": False, "codigo": exc.code, "detalle": "Enlace con error"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "detalle": str(exc)}
