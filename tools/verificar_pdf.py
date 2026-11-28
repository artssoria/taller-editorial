"""Verificador del PDF exportado: estructura, índice y números de página.

Extrae el texto de cada página del PDF (los flujos van comprimidos con
Flate, que es lo estándar en la biblioteca estándar de Python), reconstruye las
líneas por coordenada vertical y comprueba que el índice anuncia la página
correcta de cada título.

Uso:
    python3 tools/verificar_pdf.py ruta/al/libro.pdf
"""
from __future__ import annotations

import re
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from taller.pdfcore import text_width  # noqa: E402

OPERADOR = re.compile(
    rb"/(F\d) ([\d.]+) Tf 1 0 0 1 (-?[\d.]+) (-?[\d.]+) Tm \((?:\\.|[^\\()])*\) Tj"
)
ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}

# Tamaños de fuente que usa el maquetador para cada nivel de encabezado.
TAMANO_TITULO = 21.0
TAMANO_SECCION = 14.2


@dataclass
class Linea:
    y: float
    x: float
    texto: str
    fuente: str
    tamano: float


def _desescapar(bruto: bytes) -> bytes:
    salida = bytearray()
    indice = 0
    while indice < len(bruto):
        caracter = bruto[indice : indice + 1]
        if caracter == b"\\" and indice + 1 < len(bruto):
            indice += 1
            siguiente = bruto[indice : indice + 1]
            if siguiente in ESCAPES:
                salida += ESCAPES[siguiente]
            elif siguiente.isdigit():
                octal = bruto[indice : indice + 3]
                salida.append(int(octal, 8) & 0xFF)
                indice += 2
            else:
                salida += siguiente
        else:
            salida += caracter
        indice += 1
    return bytes(salida)


def lineas_de_pagina(flujo: bytes) -> list[Linea]:
    """Operadores de texto de una página, agrupados por línea (coordenada Y)."""
    piezas: dict[float, list[tuple[float, str, str, float]]] = {}
    for coincidencia in OPERADOR.finditer(flujo):
        fuente = coincidencia.group(1).decode("ascii")
        tamano = float(coincidencia.group(2))
        x = float(coincidencia.group(3))
        y = float(coincidencia.group(4))
        bruto = coincidencia.group(0)
        contenido = bruto[bruto.find(b"(") + 1 : bruto.rfind(b")")]
        texto = _desescapar(contenido).decode("cp1252", errors="replace")
        if not texto:
            continue
        clave = round(y, 1)
        piezas.setdefault(clave, []).append((x, texto, fuente, tamano))
    lineas: list[Linea] = []
    for y in sorted(piezas, reverse=True):
        for x, texto, fuente, tamano in sorted(piezas[y]):
            lineas.append(Linea(y=y, x=x, texto=texto, fuente=fuente, tamano=tamano))
    return lineas


def texto_de_pagina(lineas: list[Linea]) -> str:
    """Texto de la página en líneas legibles.

    En el PDF cada palabra justificada es un operador de texto aparte: hay que
    reconstruir el espacio que las separa a partir de la coordenada X.
    """
    por_y: dict[float, list[Linea]] = {}
    for linea in lineas:
        por_y.setdefault(linea.y, []).append(linea)
    salida: list[str] = []
    for y in sorted(por_y, reverse=True):
        partes = sorted(por_y[y], key=lambda l: l.x)
        texto = ""
        ancho_previo = 0.0
        for indice, parte in enumerate(partes):
            if indice > 0:
                hueco = parte.x - ancho_previo
                if hueco > parte.tamano * 0.12:
                    texto += " "
            texto += parte.texto
            ancho_previo = parte.x + text_width(parte.texto, parte.fuente, parte.tamano)
        salida.append(texto)
    return "\n".join(salida)


def extraer_paginas(datos: bytes) -> list[list[Linea]]:
    """Operadores de texto de cada página del PDF."""
    paginas: list[list[Linea]] = []
    for coincidencia in re.finditer(rb"(?<!end)stream\r?\n", datos):
        inicio = coincidencia.end()
        fin = datos.find(b"endstream", inicio)
        if fin == -1:
            continue
        bruto = datos[inicio:fin]
        try:
            flujo = zlib.decompress(bruto)
        except zlib.error:
            flujo = bruto
        paginas.append(lineas_de_pagina(flujo))
    return paginas


def _paginas_de_indice(paginas: list[list[Linea]]) -> set[int]:
    """Índices de las páginas que forman el índice del libro."""
    inicio: int | None = None
    for indice, lineas in enumerate(paginas):
        if any(linea.texto.strip() == "Índice" and linea.tamano >= 18 for linea in lineas):
            inicio = indice
            break
    if inicio is None:
        return set()
    resultado = {inicio}
    for indice in range(inicio + 1, len(paginas)):
        if any(linea.tamano >= TAMANO_TITULO for linea in paginas[indice]):
            break
        resultado.add(indice)
    return resultado


def _entradas_indice(paginas: list[list[Linea]]) -> list[tuple[str, int]]:
    """Lee el índice: lista de (título, página anunciada).

    Se devuelven todos los apuntes, incluidos los títulos repetidos (cada
    capítulo tiene un apartado "Objetivos"), porque cada uno apunta a una
    página distinta.
    """
    entradas: list[tuple[str, int]] = []
    for indice in _paginas_de_indice(paginas):
        texto = texto_de_pagina(paginas[indice])
        for linea in texto.splitlines():
            coincide = re.match(r"^(.*?)\s*\.(?:\s*\.)*\s*(\d+)\s*$", linea.strip())
            if not coincide:
                continue
            titulo = coincide.group(1).strip()
            if titulo:
                entradas.append((titulo, int(coincide.group(2))))
    return entradas


def _numero_de_pie(lineas: list[Linea]) -> str | None:
    """Número impreso en el pie de la página."""
    numeros = [linea.texto.strip() for linea in lineas if linea.texto.strip().isdigit()]
    return numeros[-1] if numeros else None


def _encabezados(lineas: list[Linea]) -> list[str]:
    """Títulos y secciones de la página (los que usa el índice).

    Un título largo se reparte en varias líneas: se vuelven a unir para que la
    comparación con el índice sea exacta.
    """
    titulares = [linea for linea in lineas if linea.tamano >= TAMANO_SECCION]
    titulares.sort(key=lambda l: (-l.y, l.x))
    grupos: list[list[Linea]] = []
    for linea in titulares:
        if (
            grupos
            and abs(grupos[-1][-1].y - linea.y) < linea.tamano * 1.6
            and abs(grupos[-1][0].x - linea.x) < 1.0
        ):
            grupos[-1].append(linea)
        else:
            grupos.append([linea])
    return [" ".join(p.texto for p in grupo).strip() for grupo in grupos]


def verificar(datos: bytes) -> dict[str, object]:
    """Comprueba la estructura del PDF y la coherencia del índice."""
    problemas: list[str] = []
    if not datos.startswith(b"%PDF-"):
        problemas.append("el archivo no empieza por %PDF-")
    if not datos.rstrip().endswith(b"%%EOF"):
        problemas.append("el archivo no termina por %%EOF")

    paginas = extraer_paginas(datos)
    if not paginas:
        problemas.append("no se ha podido extraer texto de ninguna página")
        return {"ok": False, "problemas": problemas, "paginas": 0, "entradas_indice": 0}

    # La portada es la primera página y no lleva número; el resto, sí.
    for indice, lineas in enumerate(paginas):
        if indice == 0:
            continue
        pie = _numero_de_pie(lineas)
        if pie is None:
            problemas.append(f"la página {indice + 1} no tiene número de pie")
            continue
        esperado = str(indice + 1)
        if pie != esperado:
            problemas.append(
                f"la página {indice + 1} muestra el número {pie} y debería mostrar {esperado}"
            )

    entradas = _entradas_indice(paginas)
    if not entradas:
        problemas.append("no se ha encontrado el índice")

    for titulo, anunciado in entradas:
        indice_objetivo = anunciado - 1
        if indice_objetivo < 0 or indice_objetivo >= len(paginas):
            problemas.append(
                f"el índice dice '{titulo}' en la página {anunciado}, que no existe"
            )
            continue
        titulos_pagina = _encabezados(paginas[indice_objetivo])
        if not any(titulo.lower() == t.lower() for t in titulos_pagina):
            problemas.append(
                f"el índice dice '{titulo}' en la página {anunciado}, "
                f"pero en esa página no hay ese título"
            )

    return {
        "ok": not problemas,
        "problemas": problemas,
        "paginas": len(paginas),
        "entradas_indice": len(entradas),
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("Uso: python3 tools/verificar_pdf.py libro.pdf")
        return 2
    ruta = Path(argv[0])
    resultado = verificar(ruta.read_bytes())
    print(f"Páginas: {resultado['paginas']}")
    print(f"Entradas del índice: {resultado['entradas_indice']}")
    for problema in resultado["problemas"]:
        print(f"  - {problema}")
    print("OK" if resultado["ok"] else "FALLO")
    return 0 if resultado["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
