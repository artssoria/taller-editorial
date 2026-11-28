"""Detector de texto corrupto en los manuscritos.

Un modelo que no respeta el idioma devuelve a veces mezclas: una palabra española
pegada a otra, caracteres de otro alfabeto o un término en inglés dentro de la
prosa. Son errores invisibles para quien ya sabe qué palabra esperaba y muy
visibles para quien no lo sabe, así que conviene detectarlos de forma mecánica
antes de que lleguen a la revisión humana.

Este módulo es la parte que usa el programa (la validación de un proyecto llama
a `revisar_texto`); `tools/lint_texto.py` es solo la línea de órdenes.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

# Se comparan por nombre Unicode. Solo se admite el latín (con y sin diacríticos)
# más los signos de puntuación que aparecen en prosa y tablas.
PERMITIDOS = {
    "LATIN",
    "SPACE",
    "DIGIT",
    "FULL STOP",
    "COMMA",
    "COLON",
    "SEMICOLON",
    "EXCLAMATION MARK",
    "QUESTION MARK",
    "HYPHEN-MINUS",
    "APOSTROPHE",
    "QUOTATION MARK",
    "LEFT DOUBLE QUOTATION MARK",
    "RIGHT DOUBLE QUOTATION MARK",
    "LEFT SINGLE QUOTATION MARK",
    "RIGHT SINGLE QUOTATION MARK",
    "SLASH",
    "BACKSLASH",
    "EQUALS SIGN",
    "PLUS SIGN",
    "ASTERISK",
    "NUMBER SIGN",
    "PERCENT SIGN",
    "LEFT PARENTHESIS",
    "RIGHT PARENTHESIS",
    "LEFT SQUARE BRACKET",
    "RIGHT SQUARE BRACKET",
    "LEFT CURLY BRACKET",
    "RIGHT CURLY BRACKET",
    "DASH",
    "HORIZONTAL BAR",
    "SECTION SIGN",
    "BULLET",
    "MIDDLE DOT",
    "DEGREE SIGN",
    "EURO SIGN",
    "TRADE MARK SIGN",
    "REGISTERED SIGN",
    "COPYRIGHT SIGN",
    "ELLIPSIS",
    "LEFTWARDS ARROW",
    "RIGHTWARDS ARROW",
    "MULTIPLICATION SIGN",
    "ALMOST EQUAL TO",
    "NOT EQUAL TO",
    "LESS-THAN OR EQUAL TO",
    "GREATER-THAN OR EQUAL TO",
    "NEWLINE",
    "TAB",
    "END OF LINE",
    "PAGE BREAK",
    "SOFT HYPHEN",
    "ZERO WIDTH JOINER",
    "ZERO WIDTH NON-JOINER",
    "NO-BREAK SPACE",
}

# Función española que, pegada a otra palabra, delata una mezcla de idiomas
# ("deQuatre", "los附录", "más详细", "se第六章").
PREFIJOS_SOSPECHOSOS = (
    "de",
    "del",
    "la",
    "las",
    "los",
    "un",
    "una",
    "con",
    "por",
    "para",
    "se",
    "su",
    "sus",
    "lo",
    "al",
    "que",
    "en",
    "es",
    "son",
    "muy",
    "más",
    "mas",
    "todo",
    "toda",
    "todos",
    "todas",
    "sin",
    "sobre",
    "entre",
)


def _patron_prefijo() -> re.Pattern[str]:
    """Prefijo español pegado a otra palabra.

    El patrón distingue mayúsculas: `deQuatre` y `los附录` son mezclas, pero
    `Este` o `contextual` son palabras normales.
    """
    alternativas = []
    for prefijo in sorted(PREFIJOS_SOSPECHOSOS, key=len, reverse=True):
        alternativas.append(re.escape(prefijo))
        alternativas.append(re.escape(prefijo.capitalize()))
    return re.compile(r"^(?:" + "|".join(alternativas) + r")(?=[A-ZÁÉÍÓÚÑÜ]|[^\x00-\x7F])")


PREFIJO_RE = _patron_prefijo()  # kept for tests and for ad-hoc checks

# Inglés frecuente que no existe en español. Solo se informa como aviso, porque
# muchos términos técnicos se usan en inglés a propósito.
INGLES = {
    "the", "and", "with", "without", "from", "that", "this", "these", "those",
    "have", "has", "had", "was", "were", "been", "being", "does", "did",
    "will", "would", "should", "could", "must", "can", "may", "might",
    "but", "you", "your", "our", "their", "they", "them", "his", "her",
    "she", "when", "where", "which", "what", "why", "how", "all", "any",
    "some", "each", "other", "more", "most", "such", "only", "own", "same",
    "too", "very", "just", "also", "about", "into", "over", "after",
    "between", "through", "during", "under", "again", "then", "once",
    "here", "there", "name", "number", "page", "book", "chapter",
    "example", "examples", "specialization", "effort", "account",
    "framework", "possible", "result", "results", "record", "records",
    "review", "source", "sources", "check", "checklist", "prompt",
    "prompts", "chat", "flow", "agent", "agents", "tool", "tools",
    "model", "models", "lab", "labs", "annex", "annexes", "appendix",
    "register", "login", "password", "email", "file", "files", "folder",
    "link", "links", "note", "notes", "table", "list", "lists", "step",
    "steps", "level", "levels", "error", "errors", "warning", "warnings",
    "input", "output", "outputs", "version", "update", "updates",
    "server", "client", "clients", "provider", "providers", "support",
    "security", "privacy", "performance", "quality", "control", "controls",
    "system", "systems", "service", "services", "software", "hardware",
    "network", "networks", "memory", "context", "token", "tokens", "code",
    "data", "database", "config", "default", "status", "staff", "weekend",
    "drive", "cloud", "live", "et", "vs",
    # Verbos y conectores frecuentes que no son español.
    "good", "bad", "because", "however", "although", "though", "therefore",
    "moreover", "whether", "perhaps", "manage", "managing", "thing", "things",
    "way", "ways", "need", "needs", "want", "wants", "make", "makes", "made",
    "take", "takes", "give", "gives", "keep", "keeps", "work", "works",
    "working", "help", "helps", "try", "tries", "find", "finds", "know",
    "knows", "think", "thinks", "look", "looks", "call", "calls", "start",
    "starts", "show", "shows", "learn", "learns", "change", "changes",
    "design", "designs", "understand", "understands", "provide", "provides",
    "include", "includes", "require", "requires", "allow", "allows",
    "prevent", "prevents", "suggest", "suggests", "create", "creates",
    "improve", "improves", "build", "builds", "read", "reads", "write",
    "writes", "run", "runs", "send", "sends", "receive", "receives",
    "select", "selects",
    "compare", "compares", "explain", "explains",
    # Particípios y sustantivos que en español tienen otra forma.
    "limitation", "limitations", "trained", "training", "deciding",
    "produced", "received", "priorities", "negativity", "asking",
    "aliasing", "implementing",
}

# Inglés que también es palabra española: no se pueden marcar sin falsos positivos.
INGLES_AMBIGUO = {
    "has", "his", "may", "son", "how", "the", "and", "of", "for", "in", "on",
    "produce", "produces", "define", "defines", "describe", "describes",
}

# Inglés que sí se usa en español técnico, en marketing o en nombres propios.
INGLES_ACEPTADO = {
    "software", "hardware", "internet", "standard", "standards", "status",
    "staff", "test", "tests", "weekend", "taller", "manager", "marketing",
    "link", "links", "live", "drive", "cloud", "token", "tokens", "prompt",
    "prompts", "chat", "flow", "agent", "agents", "tool", "tools", "model",
    "models", "lab", "labs", "checklist", "file", "files", "folder", "note",
    "notes", "level", "error", "errors", "warning", "output", "outputs",
    "input", "server", "client", "clients", "provider", "providers",
    "support", "security", "privacy", "performance", "quality", "control",
    "controls", "system", "systems", "service", "services", "data",
    "config", "default", "status", "email", "password", "login", "register",
    "review", "source", "sources", "check", "example", "examples",
    "chapter", "book", "page", "number", "name", "result", "results",
    "record", "records", "step", "steps", "version", "update", "updates",
    "memory", "context", "code", "table", "list", "lists", "account",
    "framework", "design", "possible", "effort", "specialization",
    "appendix", "annex", "annexes", "et", "vs", "protagonista", "sistema",
    "sistemas",
}

# Palabras inglesas que el modelo ha terminado con una terminación española
# ("almosto" en lugar de "almost"). Una regla general ("palabra inglesa + -o")
# daría falsos positivos con "formato", "informa" o "transforma", así que se
# registran los casos reales: cada entrada es una mezcla que se ha visto.
INGLES_INFLEXIONADO = {
    "almosto": "almost",
}

# Filas del registro de fuentes: el título de una fuente puede estar en inglés
# y es lo esperado. El resto de las tablas (glosario, comparativas) sí se revisa.
FILA_FUENTE = re.compile(r"^\s*\|\s*S-\d{3,}\s*\|")
CODIGO_EN_LINEA = re.compile(r"`[^`]*`")


def _fold(palabra: str) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFD", palabra.lower())
        if unicodedata.category(c) != "Mn"
    )


def _alfabetos(text: str) -> set[str]:
    alfabetos: set[str] = set()
    for caracter in text:
        if caracter.isalpha():
            alfabetos.add(unicodedata.name(caracter, "UNKNOWN").split()[0])
    return alfabetos


def _es_latina(caracter: str) -> bool:
    return unicodedata.name(caracter, "UNKNOWN").split()[0] == "LATIN"


def _empieza_con_ajeno(token: str) -> str | None:
    """Devuelve el prefijo español pegado a algo que no debería seguirle.

    Solo cuenta como mezcla si detrás del prefijo va una mayúscula (otra
    palabra pegada: "deQuatre") o un carácter de otro alfabeto ("los附录").
    """
    for prefijo in sorted(PREFIJOS_SOSPECHOSOS, key=len, reverse=True):
        for candidato in (prefijo, prefijo.capitalize()):
            if not token.lower().startswith(candidato.lower()):
                continue
            resto = token[len(candidato) :]
            if not resto:
                continue
            # Un acrónimo en mayúsculas ("ESD", "SLA") no es una mezcla.
            if token.isupper():
                return None
            primero = resto[0]
            if not primero.isalpha():
                continue
            if primero.isupper() or not _es_latina(primero):
                return candidato
    return None


def _nombre_propio(anterior: str, actual: str, siguiente: str) -> bool:
    """Palabra dentro de una secuencia de nombre propio ("Content and Authenticity")."""
    return bool(anterior[:1].isupper() and siguiente[:1].isupper())


def revisar_texto(texto: str, ruta: str = "") -> list[dict[str, object]]:
    """Devuelve la lista de problemas encontrados en el texto."""
    problemas: list[dict[str, object]] = []
    dentro_de_codigo = False
    es_markdown = ruta.endswith(".md")
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if linea.lstrip().startswith("```"):
            dentro_de_codigo = not dentro_de_codigo
            continue
        if dentro_de_codigo:
            continue

        # El código entre comillas invertidas es literal: no se corrige ni se
        # juzga, así que queda fuera de las comprobaciones de prosa.
        limpia = CODIGO_EN_LINEA.sub(" ", linea)

        for alfabeto in sorted(_alfabetos(limpia) - PERMITIDOS):
            problemas.append(
                {
                    "nivel": "error",
                    "tipo": "alfabeto-no-latino",
                    "ruta": ruta,
                    "linea": numero,
                    "detalle": f"alfabeto {alfabeto} en: {linea.strip()[:100]}",
                }
            )

        for token in re.findall(r"[^\s]+", limpia):
            limpio = token.strip(".,;:!?()[]{}«»\"'“”‘’*_`")
            if not limpio:
                continue
            prefijo = _empieza_con_ajeno(limpio)
            if prefijo:
                problemas.append(
                    {
                        "nivel": "error",
                        "tipo": "palabra-pegada",
                        "ruta": ruta,
                        "linea": numero,
                        "detalle": (
                            f"posible mezcla de idiomas: '{limpio}' en {linea.strip()[:100]}"
                        ),
                    }
                )

        if not es_markdown or FILA_FUENTE.match(linea):
            continue
        palabras = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", limpia)
        for indice, palabra in enumerate(palabras):
            if palabra[0].isupper():
                continue
            plegada = _fold(palabra)
            if plegada in INGLES_INFLEXIONADO:
                problemas.append(
                    {
                        "nivel": "aviso",
                        "tipo": "palabra-inglesa",
                        "ruta": ruta,
                        "linea": numero,
                        "detalle": (
                            f"'{palabra}' parece '{INGLES_INFLEXIONADO[plegada]}' "
                            f"con terminación española, en: {linea.strip()[:100]}"
                        ),
                    }
                )
                continue
            if plegada in INGLES_AMBIGUO or plegada not in INGLES:
                continue
            if plegada in INGLES_ACEPTADO:
                continue
            anterior = palabras[indice - 1] if indice > 0 else ""
            siguiente = palabras[indice + 1] if indice + 1 < len(palabras) else ""
            if _nombre_propio(anterior, palabra, siguiente):
                continue
            problemas.append(
                {
                    "nivel": "aviso",
                    "tipo": "palabra-inglesa",
                    "ruta": ruta,
                    "linea": numero,
                    "detalle": f"'{palabra}' en: {linea.strip()[:100]}",
                }
            )
    return problemas


def revisar_archivo(ruta: Path) -> list[dict[str, object]]:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        return [
            {
                "nivel": "error",
                "tipo": "codificacion",
                "ruta": str(ruta),
                "linea": 0,
                "detalle": f"no se puede leer como UTF-8: {exc}",
            }
        ]
    return revisar_texto(texto, str(ruta))
