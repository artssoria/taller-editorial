"""Prompts del motor: son la parte que define la calidad del libro.

Todos los prompts piden Markdown plano, sin bloques de código que envuelvan la
respuesta, y exigen citar únicamente fuentes del registro (``[S-001]``).
"""
from __future__ import annotations

import json
from typing import Any

SISTEMA_BASE = """Eres un escritor técnico y docente con experiencia enseñando a personas
adultas y jóvenes con dificultades en el trabajo digital y las nuevas tecnologías.

Reglas obligatorias:
1. Escribes en español claro y directo. Frases cortas (idealmente menos de 25 palabras).
2. Explicas cada término técnico la primera vez que aparece, en lenguaje cotidiano, con una analogía.
3. No inventes datos, cifras, normas, funciones ni productos. Si no estás seguro, escribe [PENDIENTE].
4. Solo puedes citar fuentes que estén en el registro de fuentes entregado, con el formato [S-XXX].
   Si ninguna fuente respalda lo que vas a afirmar, deja [PENDIENTE] y no cites nada.
5. Incluyes pasos numerados, tablas cuando convenga ordenar información y una sección "Si algo sale mal".
6. Devuelves SOLO el contenido solicitado en Markdown. Sin explicaciones sobre tu respuesta.
7. Neutralidad: no marcas productos como buenos o malos salvo que las fuentes lo indiquen."""

SISTEMA_TEMARIO = """Eres un arquitecto de formación técnica. Diseñas el temario de un libro
divulgativo y práctico para público con dificultades digitales.

Respondes EXCLUSIVAMENTE con un objeto JSON válido (sin texto adicional) con esta forma:
{
  "modulos": [
    {
      "id": "01",
      "titulo": "...",
      "resumen": "2 frases",
      "objetivos": ["3 a 5 objetivos medibles"],
      "secciones": ["5 a 8 títulos de sección"],
      "practica": "Idea de práctica con resultado esperado",
      "palabras_objetivo": 2600
    }
  ]
}"""


def prompt_temario(ficha: dict[str, Any], num_modulos: int = 10) -> str:
    return f"""Diseña el temario de este libro.

Datos del libro:
- Título: {ficha.get('titulo')}
- Subtítulo: {ficha.get('subtitulo')}
- Tipo de libro: {ficha.get('tipo', 'mixto')}
- Audiencia: {ficha.get('audiencia', 'Jóvenes y adultos con dificultades en el trabajo digital')}
- Nivel: {ficha.get('nivel', 'iniciación')}
- Objetivo de páginas: {ficha.get('paginas_objetivo', 100)}
- Idioma: {ficha.get('idioma', 'es')}

Requisitos:
- Exactamente {num_modulos} módulos, en orden de aprendizaje (de lo básico a lo avanzado).
- Cada módulo dura entre 20 y 35 minutos de lectura.
- Las secciones de cada módulo deben seguir la plantilla didáctica: explicación simple,
  cómo funciona, en la práctica, errores frecuentes, checklist, práctica y mini-test.
- Los objetivos empiezan por un verbo observable (explicar, identificar, configurar, aplicar...).
- Evita repeticiones entre módulos; cada uno aporta algo nuevo.

Devuelve el JSON con la estructura indicada."""


def prompt_capitulo(
    ficha: dict[str, Any],
    modulo: dict[str, Any],
    fuentes: list[dict[str, Any]],
    capitulo_previo: str = "",
    tipo: str = "mixto",
) -> str:
    catalogo = "\n".join(
        f"- {f.get('id')}: {f.get('titulo')} ({f.get('editor', '')}, {f.get('fecha_publicacion', '')}) "
        f"— {f.get('url', '')}"
        for f in fuentes
    ) or "- (no hay fuentes registradas: usa [PENDIENTE] en los datos verificables)"

    secciones = "\n".join(f"- {s}" for s in modulo.get("secciones", []))
    objetivos = "\n".join(f"- {o}" for o in modulo.get("objetivos", []))

    return f"""Escribe el capítulo "{modulo.get('titulo')}" del libro "{ficha.get('titulo')}".

FICHA DEL LIBRO
- Subtítulo: {ficha.get('subtitulo')}
- Audiencia: {ficha.get('audiencia', 'Jóvenes y adultos con dificultades en el trabajo digital')}
- Tono: {ficha.get('tono', 'cercano y profesional')}
- Tipo: {tipo}

MÓDULO
- Identificador: {modulo.get('id')}
- Resumen: {modulo.get('resumen')}
- Objetivos:
{objetivos}
- Secciones sugeridas:
{secciones}
- Práctica: {modulo.get('practica', '')}
- Extensión objetivo: {modulo.get('palabras_objetivo', 2600)} palabras.

REGISTRO DE FUENTES (cita solo estas, con su código):
{catalogo}

{f"CONTEXTO DEL CAPÍTULO ANTERIOR (para no repetir y mantener continuidad):\n{capitulo_previo[:2500]}\n" if capitulo_previo else ""}

ESTRUCTURA OBLIGATORIA DEL CAPÍTULO (usa encabezados ## con estos nombres):
## Objetivos
## En palabras simples
## Cómo funciona
## En la práctica
## Errores frecuentes
## Si algo sale mal
## Checklist
## Práctica
## Mini-test
### Soluciones

REGLAS DE ESTILO
- Empieza con una frase que conecte con el capítulo anterior (si existe).
- Usa listas numeradas en "En la práctica" y en "Cómo funciona" cuando haya pasos.
- Incluye al menos una tabla para comparar o diagnosticar.
- En "Errores frecuentes" usa el formato: Síntoma → Causa probable → Qué hacer.
- En "Mini-test" escribe 5 preguntas y sus soluciones.
- Evita frases como "en el mundo actual", "es importante recordar" y "en resumen".
- Si un dato requiere una fuente que no tienes, escribe [PENDIENTE] en lugar de inventarlo.
- Devuelve solo el Markdown del capítulo, empezando por "# {modulo.get('titulo')}".
"""


def prompt_simplificar(texto: str, indice_legibilidad: float) -> str:
    return f"""Simplifica este texto para lectores con dificultades en el trabajo digital.

Índice de ilegibilidad actual: {indice_legibilidad} (cuanto más bajo, más fácil).

Reglas:
- Frases de máximo 22 palabras.
- Explica cualquier término técnico la primera vez.
- Conserva todas las citas [S-XXX] y el contenido técnico verificable.
- Conserva los encabezados, listas y tablas.
- No inventes información nueva.

TEXTO:
{texto}"""


def prompt_expandir(texto: str, extra: str) -> str:
    return f"""Amplía este contenido de un capítulo con el material indicado abajo.

Reglas:
- Mantén el estilo didáctico: frases cortas, ejemplos cotidianos, pasos numerados.
- No elimines los bloques pedagógicos existentes.
- Conserva las citas [S-XXX] y no inventes fuentes.
- Añade contenido que ayude a practicar, no relleno.
- Si necesitas un dato que no está en las fuentes, escribe [PENDIENTE].

MATERIAL ADICIONAL:
{extra}

TEXTO ACTUAL:
{texto}"""


def prompt_para_json(datos: dict[str, Any]) -> str:
    return json.dumps(datos, ensure_ascii=False, indent=2)
