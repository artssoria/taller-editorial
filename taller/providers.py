"""Adaptadores de IA: OpenAI, Anthropic, Gemini, Ollama/compatibles y modo demo.

Solo biblioteca estándar (urllib). Las claves se guardan en el archivo local
``~/TallerEditorial/config/provedores.json`` con permisos 600 o se toman de
variables de entorno.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from .util import read_json, write_json

DEFAULT_TIMEOUT = 180


class ProviderError(RuntimeError):
    """Error de comunicación con el proveedor de IA."""


@dataclass
class ProviderConfig:
    nombre: str
    modelo: str = ""
    base: str = ""
    clave: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def activo(self) -> bool:
        if self.nombre == "demo":
            return True
        if self.nombre in {"ollama", "lmstudio", "vllm"}:
            return bool(self.base)
        return bool(self.clave)


@dataclass
class Respuesta:
    texto: str
    modelo: str
    proveedor: str
    uso: dict[str, Any] = field(default_factory=dict)


class Provider:
    """Interfaz común de los proveedores."""

    nombre = "base"

    def __init__(self, config: ProviderConfig) -> None:
        self.config = config

    def disponible(self) -> bool:
        return self.config.activo

    def chat(
        self,
        system: str,
        user: str,
        *,
        modelo: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 3000,
        json_mode: bool = False,
    ) -> Respuesta:  # pragma: no cover - interfaz
        raise NotImplementedError


# Errores que suelen ser temporales: la red se cae, el servicio está saturado.
REINTENTABLES = (429, 500, 502, 503, 504)


def _post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: int = DEFAULT_TIMEOUT,
    intentos: int = 3,
) -> dict[str, Any]:
    """Envía una petición JSON y devuelve la respuesta.

    Los errores transitorios (red caída, servicio saturado) se reintentan con
    espera creciente; los definitivos (clave incorrecta, petición inválida) se
    avisan enseguida.
    """
    data = json.dumps(payload).encode("utf-8")
    espera = 2.0
    ultimo_error: Exception | None = None
    for intento in range(1, intentos + 1):
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as exc:
            detalle = exc.read().decode("utf-8", errors="replace")[:800]
            ultimo_error = ProviderError(f"HTTP {exc.code} en {url}: {detalle}")
            if exc.code not in REINTENTABLES or intento == intentos:
                raise ultimo_error from exc
        except urllib.error.URLError as exc:
            ultimo_error = ProviderError(f"No se pudo conectar con {url}: {exc.reason}")
            if intento == intentos:
                raise ultimo_error from exc
        except TimeoutError as exc:
            ultimo_error = ProviderError(f"Tiempo de espera agotado en {url} ({timeout} s).")
            if intento == intentos:
                raise ultimo_error from exc
        time.sleep(espera)
        espera *= 2
    else:  # pragma: no cover - protegido por las excepciones anteriores
        raise ultimo_error or ProviderError(f"No se pudo contactar con {url}")
    try:
        return json.loads(body)
    except json.JSONDecodeError as exc:
        raise ProviderError(f"Respuesta no JSON de {url}: {body[:400]}") from exc


class OpenAICompat(Provider):
    """Compatible con la API de OpenAI: también sirve para Ollama, LM Studio y vLLM."""

    nombre = "openai"

    def __init__(self, config: ProviderConfig) -> None:
        super().__init__(config)
        self.nombre = config.nombre

    def chat(
        self,
        system: str,
        user: str,
        *,
        modelo: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 3000,
        json_mode: bool = False,
    ) -> Respuesta:
        base = (self.config.base or "https://api.openai.com/v1").rstrip("/")
        modelo_id = modelo or self.config.modelo or "gpt-4o-mini"
        headers = {"Content-Type": "application/json"}
        if self.config.clave:
            headers["Authorization"] = f"Bearer {self.config.clave}"
        payload: dict[str, Any] = {
            "model": modelo_id,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        data = _post_json(f"{base}/chat/completions", payload, headers)
        try:
            contenido = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise ProviderError(f"Respuesta inesperada de {base}: {json.dumps(data)[:300]}") from exc
        return Respuesta(
            texto=contenido or "",
            modelo=data.get("model", modelo_id),
            proveedor=self.nombre,
            uso=data.get("usage", {}),
        )


class AnthropicProvider(Provider):
    nombre = "anthropic"

    def chat(
        self,
        system: str,
        user: str,
        *,
        modelo: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 3000,
        json_mode: bool = False,
    ) -> Respuesta:
        base = (self.config.base or "https://api.anthropic.com/v1").rstrip("/")
        modelo_id = modelo or self.config.modelo or "claude-sonnet-4-5"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.config.clave,
            "anthropic-version": "2023-06-01",
        }
        if json_mode:
            system = system + "\n\nResponde EXCLUSIVAMENTE con un objeto JSON válido."
        payload = {
            "model": modelo_id,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        data = _post_json(f"{base}/messages", payload, headers)
        bloques = data.get("content", [])
        texto = "".join(b.get("text", "") for b in bloques if b.get("type") == "text")
        return Respuesta(
            texto=texto,
            modelo=data.get("model", modelo_id),
            proveedor=self.nombre,
            uso=data.get("usage", {}),
        )


class GeminiProvider(Provider):
    nombre = "gemini"

    def chat(
        self,
        system: str,
        user: str,
        *,
        modelo: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 3000,
        json_mode: bool = False,
    ) -> Respuesta:
        base = (self.config.base or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
        modelo_id = modelo or self.config.modelo or "gemini-2.5-flash"
        if json_mode:
            system = system + "\n\nResponde EXCLUSIVAMENTE con un objeto JSON válido."
        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        headers = {"Content-Type": "application/json"}
        url = f"{base}/models/{modelo_id}:generateContent"
        if self.config.clave:
            url += f"?key={self.config.clave}"
        data = _post_json(url, payload, headers)
        try:
            partes = data["candidates"][0]["content"]["parts"]
            texto = "".join(p.get("text", "") for p in partes)
        except (KeyError, IndexError) as exc:
            raise ProviderError(f"Respuesta inesperada de Gemini: {json.dumps(data)[:300]}") from exc
        return Respuesta(
            texto=texto,
            modelo=modelo_id,
            proveedor=self.nombre,
            uso=data.get("usageMetadata", {}),
        )


class DemoProvider(Provider):
    """Genera una estructura de borrador sin conexión.

    No inventa datos: produce un esqueleto con los bloques pedagógicos
    requeridos y marcadores ``[PENDIENTE]`` para que la persona complete.
    """

    nombre = "demo"

    def chat(
        self,
        system: str,
        user: str,
        *,
        modelo: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 3000,
        json_mode: bool = False,
    ) -> Respuesta:
        if json_mode:
            return Respuesta(
                texto=_demo_temario_json(user),
                modelo="demo",
                proveedor="demo",
                uso={"nota": "modo demostración sin consumo de API"},
            )
        titulo = _extract_title(user)
        secciones = _extract_sections(user)
        # El esqueleto se genera una sola vez: las secciones que el propio
        # demo añade al final no se repiten.
        ya_incluidas = {"objetivos", "checklist", "práctica", "practica", "mini-test", "soluciones"}
        partes = [
            f"# {titulo}",
            "",
            "> **Contenido en modo demostración.** Generado sin conexión para probar el flujo; "
            "completa cada sección con fuentes verificadas antes de publicar.",
            "",
            "## Objetivos",
            "",
            "- [PENDIENTE] Objetivo 1: una frase medible que el lector termina sabiendo hacer.",
            "- [PENDIENTE] Objetivo 2.",
            "- [PENDIENTE] Objetivo 3.",
            "",
            "## Tiempo estimado y requisitos",
            "",
            "- Tiempo: [PENDIENTE] minutos.",
            "- Requisitos previos: [PENDIENTE].",
            "",
        ]
        for nombre in secciones or ["En palabras simples", "En la práctica", "Errores frecuentes"]:
            if nombre.strip().lower() in ya_incluidas:
                continue
            partes += [
                f"## {nombre}",
                "",
                f"[PENDIENTE] Desarrolla **{nombre.lower()}** con un ejemplo concreto y verificable.",
                "",
            ]
        partes += [
            "## Checklist",
            "",
            "- [ ] [PENDIENTE] Primer criterio verificable.",
            "- [ ] [PENDIENTE] Segundo criterio verificable.",
            "",
            "## Práctica",
            "",
            "[PENDIENTE] Actividad práctica con resultado esperado y criterios de corrección.",
            "",
            "## Mini-test",
            "",
            "1. [PENDIENTE] Pregunta 1.",
            "2. [PENDIENTE] Pregunta 2.",
            "",
            "### Soluciones",
            "",
            "1. [PENDIENTE] Solución 1.",
            "",
        ]
        return Respuesta(
            texto="\n".join(partes),
            modelo="demo",
            proveedor="demo",
            uso={"nota": "modo demostración sin consumo de API"},
        )


def _extract_title(user: str) -> str:
    """Título del capítulo que pide el prompt."""
    coincide = re.search(r'Escribe el capítulo\s+"([^"]+)"', user)
    if coincide:
        return coincide.group(1).strip() or "Capítulo"
    for line in user.splitlines():
        if line.lower().startswith("titulo"):
            return line.split(":", 1)[1].strip() or "Capítulo"
    return "Capítulo"


def _demo_temario_json(user: str) -> str:
    """Temario de demostración: JSON válido con la estructura que espera el motor."""
    titulo = _extract_title(user)
    try:
        numero = int(user.split("Exactamente", 1)[1].split("módulos", 1)[0].strip().split()[0])
    except (IndexError, ValueError):
        numero = 10
    modulos = []
    for indice in range(1, max(1, numero) + 1):
        modulos.append(
            {
                "id": f"{indice:02d}",
                "titulo": f"Módulo {indice}: [PENDIENTE] título",
                "resumen": "[PENDIENTE] resumen de dos frases.",
                "objetivos": [
                    "[PENDIENTE] Objetivo 1: una frase medible que el lector termina sabiendo hacer.",
                    "[PENDIENTE] Objetivo 2.",
                    "[PENDIENTE] Objetivo 3.",
                ],
                "secciones": [
                    "En palabras simples",
                    "Cómo funciona",
                    "En la práctica",
                    "Errores frecuentes",
                    "Checklist",
                    "Práctica",
                    "Mini-test",
                ],
                "practica": "[PENDIENTE] idea de práctica con resultado esperado.",
                "palabras_objetivo": 2600,
            }
        )
    return json.dumps({"modulos": modulos}, ensure_ascii=False, indent=2)


def _extract_sections(user: str) -> list[str]:
    """Secciones que pide el prompt.

    Prioriza la estructura obligatoria ("## Título") y, si no aparece, la lista
    de secciones sugeridas del módulo.
    """
    lineas = user.splitlines()
    for indice, linea in enumerate(lineas):
        if "ESTRUCTURA OBLIGATORIA" not in linea.upper():
            continue
        secciones: list[str] = []
        for siguiente in lineas[indice + 1 :]:
            limpia = siguiente.strip()
            if limpia.startswith("## "):
                secciones.append(limpia[3:].strip())
            elif secciones:
                break
        if secciones:
            return secciones

    secciones = []
    capturar = False
    for linea in lineas:
        if linea.strip().lower().startswith("secciones sugeridas"):
            capturar = True
            continue
        if capturar:
            if linea.strip().startswith("-"):
                secciones.append(re.sub(r"^[-*\d.)\s]+", "", linea).strip().strip('"'))
            elif linea.strip():
                break
    return [s for s in secciones if s]


def re_line(line: str) -> bool:
    return line.strip().startswith(("1.", "2.", "3.", "-", "*"))


# --------------------------------------------------------------------------- configuración


RUTA_CONFIG_PREDETERMINADA = "config/provedores.json"

PROVEEDORES_CONOCIDOS = {
    "openai": {
        "etiqueta": "OpenAI",
        "base": "https://api.openai.com/v1",
        "modelo": "gpt-4o-mini",
        "variable_entorno": "OPENAI_API_KEY",
        "clase": OpenAICompat,
    },
    "anthropic": {
        "etiqueta": "Anthropic (Claude)",
        "base": "https://api.anthropic.com/v1",
        "modelo": "claude-sonnet-4-5",
        "variable_entorno": "ANTHROPIC_API_KEY",
        "clase": AnthropicProvider,
    },
    "gemini": {
        "etiqueta": "Google Gemini",
        "base": "https://generativelanguage.googleapis.com/v1beta",
        "modelo": "gemini-2.5-flash",
        "variable_entorno": "GEMINI_API_KEY",
        "clase": GeminiProvider,
    },
    "ollama": {
        "etiqueta": "Ollama (local, compatible OpenAI)",
        "base": "http://127.0.0.1:11434/v1",
        "modelo": "llama3.2",
        "variable_entorno": "OLLAMA_HOST",
        "clase": OpenAICompat,
    },
    "lmstudio": {
        "etiqueta": "LM Studio (local)",
        "base": "http://127.0.0.1:1234/v1",
        "modelo": "local-model",
        "variable_entorno": "LMSTUDIO_BASE",
        "clase": OpenAICompat,
    },
    "vllm": {
        "etiqueta": "vLLM (local / servidor propio)",
        "base": "http://127.0.0.1:8000/v1",
        "modelo": "local-model",
        "variable_entorno": "VLLM_BASE",
        "clase": OpenAICompat,
    },
    "demo": {
        "etiqueta": "Modo demostración (sin IA, sin conexión)",
        "base": "",
        "modelo": "demo",
        "variable_entorno": "",
        "clase": DemoProvider,
    },
}


def ruta_config(home: Any) -> Path:
    from pathlib import Path

    return Path(home) / RUTA_CONFIG_PREDETERMINADA


def cargar_config(home: Any) -> dict[str, Any]:
    ruta = ruta_config(home)
    data = read_json(ruta, {}) or {}
    proveedores = data.get("proveedores", {}) or {}
    for nombre, meta in PROVEEDORES_CONOCIDOS.items():
        entry = proveedores.setdefault(nombre, {})
        entry.setdefault("etiqueta", meta["etiqueta"])
        entry.setdefault("base", meta["base"])
        entry.setdefault("modelo", meta["modelo"])
        env_var = meta["variable_entorno"]
        if env_var and not entry.get("clave") and os.environ.get(env_var):
            entry["clave"] = os.environ[env_var]
    data.setdefault("activo", "demo")
    data["proveedores"] = proveedores
    return data


def guardar_config(home: Any, data: dict[str, Any]) -> None:
    ruta = ruta_config(home)
    write_json(ruta, data)
    try:
        os.chmod(ruta, 0o600)
    except OSError:
        pass


def obtener_proveedor(home: Any, nombre: str | None = None) -> Provider:
    data = cargar_config(home)
    nombre = nombre or data.get("activo", "demo")
    meta = PROVEEDORES_CONOCIDOS.get(nombre)
    if meta is None:
        raise ProviderError(f"Proveedor desconocido: {nombre}")
    entry = data.get("proveedores", {}).get(nombre, {})
    config = ProviderConfig(
        nombre=nombre,
        modelo=entry.get("modelo", meta["modelo"]),
        base=entry.get("base", meta["base"]),
        clave=entry.get("clave", ""),
        extra=entry.get("extra", {}),
    )
    if nombre in {"ollama", "lmstudio", "vllm"} and not config.base:
        config.base = meta["base"]
    return meta["clase"](config)


def listar_proveedores(home: Any) -> list[dict[str, Any]]:
    data = cargar_config(home)
    salida = []
    for nombre, meta in PROVEEDORES_CONOCIDOS.items():
        entry = data.get("proveedores", {}).get(nombre, {})
        config = ProviderConfig(
            nombre=nombre,
            modelo=entry.get("modelo", meta["modelo"]),
            base=entry.get("base", meta["base"]),
            clave=entry.get("clave", ""),
        )
        disponible = meta["clase"](config).disponible()
        salida.append(
            {
                "nombre": nombre,
                "etiqueta": meta["etiqueta"],
                "modelo": config.modelo,
                "base": config.base,
                "tiene_clave": bool(config.clave),
                "disponible": disponible,
                "activo": data.get("activo") == nombre,
                "variable_entorno": meta["variable_entorno"],
            }
        )
    return salida
