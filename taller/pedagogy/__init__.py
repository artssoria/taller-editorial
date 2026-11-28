"""Motor pedagógico: legibilidad, plantillas por tipo de libro y validadores.

El objetivo es que un lector joven o adulto con dificultades en el trabajo
digital pueda seguir el libro sin ayuda: lenguaje claro, secciones cortas,
ejemplos concretos, checklists y una vía de recuperación cuando algo falla.
"""
from __future__ import annotations

import re
from typing import Any

from ..markup import blocks_to_plain_text, inline_to_text, parse_markdown
from ..research import validar_citas
from ..util import strip_markdown

# ------------------------------------------------------------------ legibilidad

VOCALES = "aeiouáéíóúü"
SILABAS_PESIMISTAS = 2.5  # constante de Fernández Huerta


def contar_silabas(palabra: str) -> int:
    palabra = re.sub(r"[^a-záéíóúüñ]", "", palabra.lower())
    if not palabra:
        return 0
    if len(palabra) <= 3:
        return 1
    palabra = re.sub(r"[aeiouáéíóúü]+", lambda m: m.group(0), palabra)
    grupos = re.findall(r"[aeiouáéíóúü]+", palabra)
    silabas = len(grupos)
    if palabra.endswith(("e", "é")) and silabas > 1 and not re.search(r"[aeiouáéíóúü]{2}", palabra[-3:]):
        silabas -= 1
    return max(1, silabas)


def ilegibilidad(palabra: str) -> float:
    """Grados de ilegibilidad de Fernández Huerta (0-100, más bajo = más fácil)."""
    palabra = palabra.lower()
    if not palabra:
        return 0.0
    silabas = contar_silabas(palabra)
    largo = len(palabra)
    total = 0.0
    if silabas == 1:
        total += 2.0
    elif silabas == 2:
        total += 1.0
    elif silabas == 4:
        total += 1.0
    elif silabas >= 5:
        total += 2.0
    if largo > 15:
        total += 3.0
    elif largo > 10:
        total += 2.0
    elif largo > 6:
        total += 1.0
    return total


def prosa_para_legibilidad(texto: str) -> str:
    """Extrae solo la prosa (párrafos y citas) para medir legibilidad.

    Las listas, tablas y bloques de código se excluyen: miden la claridad de la
    prosa, que es donde un lector con dificultades se pierde.
    """
    bloques = parse_markdown(texto)
    partes: list[str] = []
    for bloque in bloques:
        if bloque.get("type") in {"paragraph", "quote"}:
            partes.append(blocks_to_plain_text([bloque]))
    return "\n\n".join(partes)


def analizar_legibilidad(texto: str) -> dict[str, Any]:
    palabras = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", texto)
    if not palabras:
        return {"palabras": 0, "frases": 0, "indice": 0.0, "longitud_palabra": 0.0, "nivel": "sin texto"}
    frases = [f for f in re.split(r"[.!?;:]\s+|\n+", texto) if f.strip()]
    total_palabras = len(palabras)
    total_silabas = sum(contar_silabas(p) for p in palabras)
    total_ileg = sum(ilegibilidad(p) for p in palabras)
    longitud_palabra = total_palabras / max(1, len(frases))
    if longitud_palabra == 0:
        return {"palabras": 0, "frases": 0, "indice": 0.0, "longitud_palabra": 0.0, "nivel": "sin texto"}
    L = 100 * (total_silabas / total_palabras)
    P = total_palabras / len(frases)
    if P <= 0:
        return {"palabras": 0, "frases": 0, "indice": 0.0, "longitud_palabra": 0.0, "nivel": "sin texto"}
    T = total_ileg / total_palabras
    indice = 0.588 * L - 0.296 * P - 15.8
    if T > 3:
        indice += 6
    indice = max(0.0, round(indice, 1))
    if indice < 50:
        nivel = "muy fácil"
    elif indice < 60:
        nivel = "fácil"
    elif indice < 70:
        nivel = "normal"
    elif indice < 80:
        nivel = "bastante difícil"
    elif indice < 90:
        nivel = "difícil"
    else:
        nivel = "muy difícil"
    return {
        "palabras": total_palabras,
        "frases": len(frases),
        "silabas": total_silabas,
        "indice": indice,
        "longitud_palabra": round(longitud_palabra, 1),
        "nivel": nivel,
    }


# Comillas y comillas invertidas: un marcador entrecomillado es un ejemplo de
# cómo escribirlo, no un hueco de contenido.
COMILLAS = ('"', "'", "«", "»", "`")
# Palabras que delatan que la frase está hablando del marcador, no dejándolo.
PALABRAS_DE_MENCION = (
    "marcador",
    "marcadores",
    "placeholder",
    "literal",
    "escribe",
    "escribir",
    "deja",
    "dejar",
    "pon",
    "poner",
    "sustituye",
    "sustituir",
    "reemplaza",
    "reemplazar",
    "completa",
    "completar",
    "hasta",
)


def _es_mencion_marcador(texto: str, inicio: int, fin: int) -> bool:
    """¿El marcador se menciona o es de verdad un hueco de contenido?"""
    antes = texto[max(0, inicio - 3) : inicio]
    despues = texto[fin : fin + 3]
    if any(c in antes for c in COMILLAS) or any(c in despues for c in COMILLAS):
        return True
    linea_inicio = texto.rfind("\n", 0, inicio) + 1
    frase = texto[linea_inicio:inicio].lower()
    return any(palabra in frase for palabra in PALABRAS_DE_MENCION)


def marcadores_pendientes(texto: str) -> list[str]:
    """Detecta marcadores [PENDIENTE] usados como hueco real de contenido.

    Una mención del marcador (entrecomillada o dentro de una frase que explica
    cómo se escribe) no es un error; un marcador que ocupa el sitio del
    contenido, sí.
    """
    encontrados: list[str] = []
    for coincidencia in re.finditer(r"\[PENDIENTE\]", texto):
        inicio, fin = coincidencia.start(), coincidencia.end()
        if _es_mencion_marcador(texto, inicio, fin):
            continue
        linea = texto[texto.rfind("\n", 0, inicio) + 1 : texto.find("\n", fin)]
        encontrados.append(linea.strip()[:60])
    return encontrados


def frases_largas(texto: str, limite: int = 32) -> list[dict[str, Any]]:
    """Frases con demasiadas palabras: el punto donde un lector se pierde."""
    resultado: list[dict[str, Any]] = []
    for frase in re.split(r"[.!?]\s+|\n+", texto):
        palabras = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", frase)
        if len(palabras) > limite:
            resultado.append({"palabras": len(palabras), "inicio": frase.strip()[:120]})
    return resultado


# ------------------------------------------------------------------ plantillas

BLOQUES_PEDAGOGICOS = {
    "conceptual": [
        "Objetivos",
        "En palabras simples",
        "Cómo funciona",
        "En la práctica",
        "Errores frecuentes",
        "Checklist",
        "Práctica",
        "Mini-test",
    ],
    "procedural": [
        "Objetivos",
        "Antes de empezar",
        "Herramientas y materiales",
        "Pasos",
        "Si algo sale mal",
        "Errores frecuentes",
        "Checklist",
        "Práctica",
        "Mini-test",
    ],
    "lenguaje": [
        "Objetivos",
        "Vocabulario clave",
        "Explicación y ejemplos",
        "En la práctica",
        "Errores frecuentes",
        "Checklist",
        "Práctica",
        "Mini-test",
    ],
    "mixto": [
        "Objetivos",
        "En palabras simples",
        "Cómo funciona",
        "En la práctica",
        "Errores frecuentes",
        "Checklist",
        "Práctica",
        "Mini-test",
    ],
}

SINONIMOS_BLOQUE = {
    "objetivos": ["objetivos de aprendizaje", "qué vas a aprender", "objetivos"],
    "en palabras simples": ["en palabras simples", "explicación simple", "la idea en corto"],
    "cómo funciona": ["cómo funciona", "detrás de bambalinas", "qué ocurre internamente"],
    "en la práctica": ["en la práctica", "paso a paso", "guía práctica"],
    "errores frecuentes": ["errores frecuentes", "errores comunes", "problemas habituales"],
    "checklist": ["checklist", "lista de comprobación", "autoevaluación"],
    "práctica": ["práctica", "laboratorio", "ejercicio práctico"],
    "mini-test": ["mini-test", "mini test", "autoevaluación final", "repaso"],
    "antes de empezar": ["antes de empezar", "preparación", "requisitos"],
    "herramientas y materiales": ["herramientas y materiales", "qué necesitas", "materiales"],
    "pasos": ["pasos", "procedimiento", "guía paso a paso"],
    "si algo sale mal": ["si algo sale mal", "diagnóstico", "qué hacer si falla"],
    "vocabulario clave": ["vocabulario clave", "vocabulario", "palabras clave"],
    "explicación y ejemplos": ["explicación y ejemplos", "explicación", "ejemplos"],
}


def normalizar(titulo: str) -> str:
    return re.sub(r"[^a-z0-9áéíóúüñ ]", "", titulo.lower()).strip()


def bloques_presentes(cuerpo: str) -> set[str]:
    """Devuelve el conjunto de bloques pedagógicos detectados en el capítulo."""
    bloques = parse_markdown(cuerpo)
    titulos = [
        normalizar(inline_to_text(b["inline"]))
        for b in bloques
        if b.get("type") == "heading" and b.get("level", 2) <= 3
    ]
    encontrados: set[str] = set()
    for titulo in titulos:
        for canonico, alias in SINONIMOS_BLOQUE.items():
            if any(normalizar(a) == titulo for a in alias) or titulo in [normalizar(a) for a in alias]:
                encontrados.add(canonico)
                break
    return encontrados


def secciones_largas(cuerpo: str, limite_palabras: int = 250) -> list[dict[str, Any]]:
    """Secciones que superan el límite de palabras recomendado."""
    bloques = parse_markdown(cuerpo)
    resultado: list[dict[str, Any]] = []
    actual = "(inicio)"
    conteo = 0
    for bloque in bloques:
        if bloque.get("type") == "heading":
            if conteo > limite_palabras:
                resultado.append({"seccion": actual, "palabras": conteo})
            actual = inline_to_text(bloque["inline"])
            conteo = 0
            continue
        texto = blocks_to_plain_text([bloque])
        conteo += len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", texto))
    if conteo > limite_palabras:
        resultado.append({"seccion": actual, "palabras": conteo})
    return resultado


def terminos_tecnicos(texto: str) -> list[str]:
    """Palabras en mayúsculas sustained o entre comillas: candidatos a glosario."""
    limpio = re.sub(r"```.*?```", " ", texto, flags=re.DOTALL)
    limpio = re.sub(r"`[^`]+`", " ", limpio)
    candidatos = set(re.findall(r"\b([A-Z]{2,}(?:[A-Za-z0-9]*))\b", limpio))
    ignorar = {"IA", "PDF", "URL", "HTML", "CSS", "JSON", "API", "HTTP", "HTTPS", "ID", "OK"}
    candidatos = {c for c in candidatos if c not in ignorar and 2 < len(c) <= 12}
    # No son términos: nombres de archivo o rutas (POLITICA-IA.md, cap/01.md).
    candidatos = {c for c in candidatos if not re.search(rf"{re.escape(c)}\.(md|json|yaml|py|html|csv)\b", limpio)}
    candidatos = {c for c in candidatos if not any(ch.isdigit() for ch in c)}
    candidatos = {c for c in candidatos if "-" not in c and "_" not in c}
    # Frases entre comillas: solo las cortas y conMayúscula inicial se consideran términos.
    for frase in re.findall(r'"([^"\n]{3,40})"', limpio):
        palabras = frase.split()
        if not (1 <= len(palabras) <= 2):
            continue
        if not frase[:1].isupper() and not frase[:1].isdigit():
            continue
        if frase.endswith((".", ",", ";", "?", ":")) or "," in frase:
            continue
        if frase.lower() in {"sí", "no", "hola", "gracias"}:
            continue
        if any(ch.isdigit() for ch in frase) or "-" in frase or "_" in frase:
            continue
        if re.fullmatch(r"[A-Z]{2,}", frase) and len(frase) > 6:
            continue
        candidatos.add(frase)
    return sorted(candidatos)


# ------------------------------------------------------------------ validadores

NIVELES_LECTURA_MAX = 90.0
LIMITE_FRASE_PALABRAS = 32


def validar_capitulo(
    cuerpo: str,
    *,
    tipo: str = "mixto",
    fuentes: list[dict[str, Any]] | None = None,
    palabras_min: int = 900,
    palabras_max: int = 4200,
) -> dict[str, Any]:
    """Ejecuta todas las comprobaciones pedagógicas de un capítulo."""
    fuentes = fuentes or []
    tipo = tipo if tipo in BLOQUES_PEDAGOGICOS else "mixto"
    requeridos = BLOQUES_PEDAGOGICOS[tipo]
    presentes = bloques_presentes(cuerpo)
    faltantes = [b for b in requeridos if b.lower() not in presentes]
    prosa = prosa_para_legibilidad(cuerpo)
    legibilidad = analizar_legibilidad(prosa)
    citas = validar_citas(cuerpo, fuentes)
    largas = secciones_largas(cuerpo)
    palabras = len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", strip_markdown(cuerpo)))
    frases_cortas = frases_largas(prosa)

    avisos: list[str] = []
    errores: list[str] = []

    if faltantes:
        errores.append("Faltan bloques pedagógicos: " + ", ".join(faltantes))
    if palabras < palabras_min:
        avisos.append(f"Capítulo corto: {palabras} palabras (mínimo recomendado {palabras_min}).")
    if palabras > palabras_max:
        avisos.append(f"Capítulo largo: {palabras} palabras (máximo recomendado {palabras_max}).")
    if legibilidad["indice"] > NIVELES_LECTURA_MAX:
        avisos.append(
            f"Legibilidad {legibilidad['indice']} ({legibilidad['nivel']}); se recomienda ≤ {NIVELES_LECTURA_MAX}."
        )
    if not citas["ok"]:
        errores.append("Citas sin fuente registrada: " + ", ".join(citas["huerfanas"]))
    if largas:
        avisos.append(
            "Secciones demasiado extensas: "
            + "; ".join(f"{s['seccion']} ({s['palabras']} palabras)" for s in largas[:5])
        )
    if frases_cortas:
        avisos.append(
            f"{len(frases_cortas)} frases de más de {LIMITE_FRASE_PALABRAS} palabras: divídelas."
        )
    pendientes = marcadores_pendientes(cuerpo)
    if pendientes:
        errores.append(
            f"El capítulo contiene {len(pendientes)} marcadores [PENDIENTE] sin completar."
        )

    return {
        "ok": not errores,
        "errores": errores,
        "avisos": avisos,
        "palabras": palabras,
        "palabras_prosa": legibilidad["palabras"],
        "legibilidad": legibilidad,
        "citas": citas,
        "bloques_presentes": sorted(presentes),
        "bloques_faltantes": faltantes,
        "secciones_largas": largas,
        "frases_largas": frases_cortas[:10],
        "terminos_candidatos": terminos_tecnicos(cuerpo)[:40],
    }


def validar_glosario(cuerpo: str, glosario: str) -> dict[str, Any]:
    """Comprueba que los términos del glosario existan y estén en formato tabla."""
    lineas = [l for l in glosario.splitlines() if l.strip().startswith("|")]
    entradas = 0
    for linea in lineas:
        if re.match(r"^\s*\|[\s:\-|]+\|\s*$", linea):
            continue
        entradas += 1
    candidatos = terminos_tecnicos(cuerpo)
    faltan = [t for t in candidatos if t.lower() not in glosario.lower()]
    return {
        "ok": entradas > 1,
        "entradas": max(0, entradas - 1),
        "terminos_sin_definir": faltan,
        "detalle": (
            "Revisa los términos sugeridos: no todos necesitan entrar en el glosario."
            if faltan
            else "Glosario completo."
        ),
    }


def presupuesto_paginas(
    palabras_totales: int,
    palabras_por_pagina: int = 380,
    paginas_extra: int = 10,
    objetivo: int = 100,
) -> dict[str, Any]:
    """Estima páginas a partir del volumen de texto.

    Los valores por defecto salen de la maquetación real en A4: una página de
    texto admite del orden de 380 palabras y el libro necesita unas diez
    páginas de portada, ficha, índice y bibliografía.
    """
    estimadas = round(palabras_totales / palabras_por_pagina) + paginas_extra
    diferencia = estimadas - objetivo
    return {
        "palabras": palabras_totales,
        "paginas_estimadas": estimadas,
        "objetivo": objetivo,
        "diferencia": diferencia,
        "estado": "en rango" if abs(diferencia) <= 6 else ("por debajo" if diferencia < 0 else "por encima"),
        "palabras_por_pagina": palabras_por_pagina,
    }
