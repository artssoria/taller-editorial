"""Exportador PDF: maquetación del libro con portada, índice, capítulos y pies.

Usa ``taller.pdfcore`` (escritor PDF propio) y el mismo AST de Markdown que
HTML y EPUB, de modo que los tres formatos salen del mismo contenido.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from ..markup import blocks_to_plain_text, inline_to_text, parse_markdown
from ..pdfcore import Canvas, PDFDocument, caracteres_no_winansi, text_width, wrap_text
from .model import ErrorExportador, Libro

MARGEN_IZQ = 64.0
MARGEN_DER = 64.0
MARGEN_SUP = 72.0
MARGEN_INF = 68.0

TINTA = (0.11, 0.12, 0.14)
GRIS = (0.42, 0.45, 0.50)
ACENTO = (0.12, 0.44, 0.92)
CLARO = (0.96, 0.97, 0.98)


@dataclass
class Maquetador:
    """Motor de composición de páginas."""

    libro: Libro
    tamano: str = "A4"
    paginas: list[Canvas] = field(default_factory=list)
    indice_paginas: dict[str, int] = field(default_factory=dict)
    toc: list[tuple[str, int, int]] = field(default_factory=list)  # (título, nivel, índice de página de contenido)
    indice_canvases: list[Canvas] = field(default_factory=list)

    def __post_init__(self) -> None:
        sizes = {"A4": (595.28, 841.89), "6x9": (432.0, 648.0)}
        self.page_w, self.page_h = sizes.get(self.tamano.upper(), sizes["A4"])
        self.ancho = self.page_w - MARGEN_IZQ - MARGEN_DER
        self.y = self.page_h - MARGEN_SUP
        self.canvas: Canvas | None = None

    # ---------------------------------------------------------------- páginas
    def nueva_pagina(self) -> Canvas:
        self.canvas = Canvas(self.page_w, self.page_h)
        self.paginas.append(self.canvas)
        self.y = self.page_h - MARGEN_SUP
        return self.canvas

    def asegurar(self, alto: float) -> None:
        if self.canvas is None:
            self.nueva_pagina()
        if self.y - alto < MARGEN_INF:
            self.nueva_pagina()

    @property
    def pagina_actual(self) -> int:
        return len(self.paginas)

    # ---------------------------------------------------------------- texto
    def parrafo(
        self,
        texto: str,
        *,
        size: float = 10.8,
        leading: float = 15.2,
        font: str = "F4",
        indent: float = 0.0,
        color: tuple = TINTA,
        align: str = "justify",
    ) -> None:
        ancho = self.ancho - indent
        for linea in wrap_text(texto, font, size, ancho):
            self.asegurar(leading)
            assert self.canvas is not None
            x = MARGEN_IZQ + indent
            if align == "justify":
                palabras = linea.split()
                if len(palabras) > 1:
                    # El hueco natural entre palabras más el sobrante repartido.
                    hueco = text_width(" ", font, size)
                    sobrante = ancho - text_width(linea, font, size)
                    espacio = hueco + max(0.0, sobrante) / (len(palabras) - 1)
                    for indice, palabra in enumerate(palabras):
                        if indice:
                            x += espacio
                        self.canvas.text(x, self.y, palabra, font, size, color)
                        x += text_width(palabra, font, size)
                else:
                    self.canvas.text(x, self.y, linea, font, size, color)
            elif align == "center":
                x += (ancho - text_width(linea, font, size)) / 2
                self.canvas.text(x, self.y, linea, font, size, color)
            else:
                self.canvas.text(x, self.y, linea, font, size, color)
            self.y -= leading

    def espaciado(self, cantidad: float = 6.0) -> None:
        self.y -= cantidad

    # ---------------------------------------------------------------- bloques
    def heading(self, texto: str, nivel: int) -> None:
        if nivel == 1:
            self.asegurar(70)
            assert self.canvas is not None
            self.canvas.rect(MARGEN_IZQ, self.y - 4, 46, 3, fill=ACENTO)
            self.y -= 22
            for linea in wrap_text(texto, "F2", 21, self.ancho):
                self.asegurar(27)
                assert self.canvas is not None
                self.canvas.text(MARGEN_IZQ, self.y, linea, "F2", 21, TINTA)
                self.y -= 26
            self.y -= 8
        elif nivel == 2:
            self.asegurar(40)
            self.y -= 10
            for linea in wrap_text(texto, "F2", 14.2, self.ancho):
                self.asegurar(19)
                assert self.canvas is not None
                self.canvas.text(MARGEN_IZQ, self.y, linea, "F2", 14.2, TINTA)
                self.y -= 18.5
            self.y -= 4
        else:
            self.asegurar(30)
            self.y -= 6
            for linea in wrap_text(texto, "F2", 11.8, self.ancho):
                self.asegurar(16)
                assert self.canvas is not None
                self.canvas.text(MARGEN_IZQ, self.y, linea, "F2", 11.8, (0.2, 0.23, 0.28))
                self.y -= 16
            self.y -= 2

    def lista(self, bloque: dict[str, Any]) -> None:
        ordered = bloque.get("ordered")
        numero = 1
        sangria = 20.0
        for item in bloque.get("items", []):
            marcador = f"{numero}." if ordered else "•"
            numero += 1
            texto = inline_to_text(item["inline"])
            self.asegurar(16)
            assert self.canvas is not None
            self.canvas.text(MARGEN_IZQ + 4, self.y, marcador, "F4", 10.8, TINTA)
            for linea in wrap_text(texto, "F4", 10.8, self.ancho - sangria):
                self.asegurar(15.2)
                assert self.canvas is not None
                self.canvas.text(MARGEN_IZQ + sangria, self.y, linea, "F4", 10.8, TINTA)
                self.y -= 15.2
            for hijo in item.get("children", []):
                self.bloque(hijo)
            self.y -= 1.5

    def cita(self, bloque: dict[str, Any]) -> None:
        assert self.canvas is not None
        y_ini = self.y
        for sub in bloque.get("blocks", []):
            texto = blocks_to_plain_text([sub]).strip()
            if texto:
                self.parrafo(texto, indent=18, color=(0.25, 0.3, 0.38), align="left")
        y_fin = self.y
        self.canvas.rect(MARGEN_IZQ, y_fin, 2.5, y_ini - y_fin, fill=ACENTO)
        self.espaciado(4)

    def codigo(self, bloque: dict[str, Any]) -> None:
        lineas = (bloque.get("text", "") or "").split("\n") or [""]
        self.espaciado(4)
        alto = min(len(lineas) * 12.2 + 12, 420)
        self.asegurar(min(alto, 260))
        assert self.canvas is not None
        y_fin = self.y - alto + 12
        self.canvas.rect(MARGEN_IZQ, y_fin, self.ancho, alto, fill=CLARO)
        y = self.y - 8
        for linea in lineas:
            self.asegurar(12.2)
            assert self.canvas is not None
            for trozo in wrap_text(linea, "F6", 8.8, self.ancho - 16)[:2]:
                self.canvas.text(MARGEN_IZQ + 8, y, trozo, "F6", 8.8, (0.15, 0.18, 0.22))
                y -= 12.2
        self.y = y_fin - 4

    def tabla(self, bloque: dict[str, Any]) -> None:
        header = bloque.get("header", [])
        rows = bloque.get("rows", [])
        if not header:
            return
        n = len(header)
        pesos = []
        for indice in range(n):
            maximo = len(inline_to_text(header[indice]))
            for fila in rows:
                if indice < len(fila):
                    maximo = max(maximo, len(inline_to_text(fila[indice])))
            pesos.append(max(8, min(maximo, 40)))
        total = sum(pesos)
        anchos = [self.ancho * p / total for p in pesos]

        def dibujar_fila(celdas: list[Any], es_encabezado: bool) -> None:
            textos = [inline_to_text(c) for c in celdas]
            alturas = []
            for indice, texto in enumerate(textos):
                alturas.append(len(wrap_text(texto, "F2" if es_encabezado else "F4", 9.2, anchos[indice] - 10)))
            alto = max(alturas) * 11.8 + 8
            self.asegurar(alto)
            assert self.canvas is not None
            y_top = self.y
            x = MARGEN_IZQ
            for indice, texto in enumerate(textos):
                ancho = anchos[indice]
                if es_encabezado:
                    self.canvas.rect(x, y_top - alto + 4, ancho, alto - 4, fill=(0.93, 0.95, 0.98))
                lineas = wrap_text(texto, "F2" if es_encabezado else "F4", 9.2, ancho - 10)
                y = y_top - 12
                for linea in lineas:
                    self.canvas.text(x + 5, y, linea, "F2" if es_encabezado else "F4", 9.2, TINTA)
                    y -= 11.8
                self.canvas.rect(x, y_top - alto + 4, ancho, alto - 4, stroke=(0.82, 0.85, 0.9))
                x += ancho
            self.y = y_top - alto

        dibujar_fila(header, True)
        for fila in rows:
            dibujar_fila(fila, False)
        self.espaciado(6)

    def hr(self) -> None:
        self.asegurar(16)
        assert self.canvas is not None
        self.canvas.line(MARGEN_IZQ, self.y, MARGEN_IZQ + self.ancho, self.y, 0.5, (0.85, 0.87, 0.9))
        self.espaciado(10)

    def bloque(self, bloque: dict[str, Any]) -> None:
        tipo = bloque.get("type")
        if tipo == "heading":
            self.heading(inline_to_text(bloque["inline"]), bloque.get("level", 2))
        elif tipo == "paragraph":
            texto = inline_to_text(bloque["inline"]).strip()
            if texto:
                self.parrafo(texto)
                self.espaciado(3.5)
        elif tipo == "list":
            self.lista(bloque)
            self.espaciado(3)
        elif tipo == "quote":
            self.cita(bloque)
        elif tipo == "code":
            self.codigo(bloque)
        elif tipo == "table":
            self.tabla(bloque)
        elif tipo == "hr":
            self.hr()
        elif tipo == "pagebreak":
            self.nueva_pagina()

    # ---------------------------------------------------------------- portada
    def portada(self) -> None:
        ficha = self.libro.ficha
        canvas = self.nueva_pagina()
        y = self.page_h - 150
        canvas.rect(0, self.page_h - 26, self.page_w, 26, fill=ACENTO)
        for linea in wrap_text(self.libro.titulo, "F2", 30, self.ancho - 40):
            canvas.text(MARGEN_IZQ, y, linea, "F2", 30, TINTA)
            y -= 36
        y -= 10
        if self.libro.subtitulo:
            for linea in wrap_text(self.libro.subtitulo, "F3", 14, self.ancho - 40):
                canvas.text(MARGEN_IZQ, y, linea, "F3", 14, GRIS)
                y -= 19
        y -= 24
        canvas.line(MARGEN_IZQ, y, MARGEN_IZQ + 120, y, 1.4, ACENTO)
        y -= 34
        canvas.text(MARGEN_IZQ, y, self.libro.autor, "F2", 12.5, TINTA)
        y -= 18
        canvas.text(
            MARGEN_IZQ,
            y,
            f"{ficha.get('editorial', 'Taller Editorial')} · {ficha.get('anio', date.today().year)} · "
            f"Edición {ficha.get('edicion', '1.0')}",
            "F4",
            10.5,
            GRIS,
        )
        y -= 40
        descripcion = ficha.get("descripcion", "")
        if descripcion:
            for linea in wrap_text(descripcion, "F4", 10.5, self.ancho - 40)[:6]:
                canvas.text(MARGEN_IZQ, y, linea, "F4", 10.5, (0.25, 0.28, 0.33))
                y -= 15
        canvas.rect(0, 0, self.page_w, 8, fill=(0.9, 0.92, 0.95))

    def ficha_edicion(self) -> None:
        ficha = self.libro.ficha
        self.nueva_pagina()
        self.heading("Ficha de la edición", 1)
        filas = [
            ("Título", self.libro.titulo),
            ("Subtítulo", self.libro.subtitulo),
            ("Autoría", self.libro.autor),
            ("Editorial", ficha.get("editorial", "Taller Editorial")),
            ("Año", str(ficha.get("anio", date.today().year))),
            ("Edición", str(ficha.get("edicion", "1.0"))),
            ("Idioma", self.libro.idioma),
            ("Licencia", ficha.get("licencia", "CC BY-NC-SA 4.0")),
            ("Módulos", str(len(self.libro.capitulos))),
            ("Fuentes citadas", str(len(self.libro.fuentes))),
        ]
        for etiqueta, valor in filas:
            if not valor:
                continue
            self.parrafo(f"{etiqueta}: {valor}", align="left")
            self.espaciado(1)
        if self.libro.advertencias:
            self.espaciado(8)
            self.heading("Advertencias de seguridad", 2)
            for advertencia in self.libro.advertencias:
                self.parrafo(advertencia, color=(0.55, 0.25, 0.05), align="left")
                self.espaciado(4)
        self.espaciado(10)
        self.parrafo(
            "Esta publicación es un material educativo. Los ejemplos, comandos y procedimientos deben "
            "revisarse contra la documentación oficial del fabricante o del servicio antes de aplicarse "
            "en producción.",
            size=9.6,
            color=GRIS,
            align="left",
        )

    # ---------------------------------------------------------------- contenido
    def capitulo(self, capitulo: dict[str, Any]) -> None:
        self.nueva_pagina()
        self.indice_paginas[capitulo["id"]] = self.pagina_actual
        self.toc.append((capitulo["titulo"], 1, self.pagina_actual))
        bloques = parse_markdown(capitulo["cuerpo"])
        # El título del capítulo lo compone el maquetador con su propio estilo;
        # el encabezado del Markdown se elimina para no duplicarlo.
        if bloques and bloques[0].get("type") == "heading" and bloques[0].get("level") == 1:
            bloques = bloques[1:]
        self.heading(capitulo["titulo"], 1)
        for bloque in bloques:
            es_seccion = bloque.get("type") == "heading" and bloque.get("level") == 2
            self.bloque(bloque)
            if es_seccion:
                # La página se anota después de dibujar el encabezado: si no
                # cabía en la página anterior, el maquetador abre una nueva y el
                # índice debe apuntar a esa.
                titulo = inline_to_text(bloque["inline"])
                self.indice_paginas[f"{capitulo['id']}:{titulo}"] = self.pagina_actual
                self.toc.append((titulo, 2, self.pagina_actual))

    def apendice(self, titulo: str, markdown: str) -> None:
        self.nueva_pagina()
        self.toc.append((titulo, 1, self.pagina_actual))
        self.heading(titulo, 1)
        for bloque in parse_markdown(markdown):
            self.bloque(bloque)

    # ---------------------------------------------------------------- índice
    def _dibujar_indice(self, paginas_indice: int) -> list[Canvas]:
        """Dibuja el índice asumiendo ``paginas_indice`` páginas de índice."""
        canvases: list[Canvas] = []
        canvas = Canvas(self.page_w, self.page_h)
        canvases.append(canvas)
        y = self.page_h - MARGEN_SUP
        canvas.rect(MARGEN_IZQ, y - 4, 46, 3, fill=ACENTO)
        y -= 26
        canvas.text(MARGEN_IZQ, y, "Índice", "F2", 19, TINTA)
        y -= 30

        for titulo, nivel, pagina_contenido in self.toc:
            if y < MARGEN_INF + 14:
                canvas = Canvas(self.page_w, self.page_h)
                canvases.append(canvas)
                y = self.page_h - MARGEN_SUP
            indent = 0 if nivel == 1 else 16
            size = 10.6 if nivel == 1 else 9.8
            font = "F2" if nivel == 1 else "F4"
            numero = paginas_indice + pagina_contenido
            ancho_titulo = self.ancho - 46 - indent
            lineas = wrap_text(titulo, font, size, ancho_titulo)
            texto = lineas[0]
            ancho_texto = text_width(texto, font, size)
            x = MARGEN_IZQ + indent
            canvas.text(x, y, texto, font, size, TINTA if nivel == 1 else GRIS)
            x_dots = x + ancho_texto + 6
            limite = MARGEN_IZQ + self.ancho - 24
            while x_dots < limite:
                canvas.text(x_dots, y, ".", "F4", size, (0.75, 0.78, 0.82))
                x_dots += 4.2
            canvas.text(MARGEN_IZQ + self.ancho - 20, y, str(numero), "F4", size, TINTA)
            y -= 16 if nivel == 1 else 14.5
        return canvases

    def construir_indice(self) -> None:
        """Dibuja el índice y ajusta el número de páginas hasta que cuadre.

        Los números del índice dependen de cuántas páginas ocupe el propio
        índice, así que se dibuja, se comprueba el resultado y se repite si no
        coincide.
        """
        estimadas = self._estimar_paginas_indice()
        canvases: list[Canvas] = []
        for _ in range(5):
            canvases = self._dibujar_indice(estimadas)
            if len(canvases) == estimadas:
                break
            estimadas = len(canvases)
        self.indice_canvases = canvases

    def _estimar_paginas_indice(self) -> int:
        entradas = len(self.toc)
        capacidad = int((self.page_h - MARGEN_SUP - MARGEN_INF - 60) / 14.5)
        return max(1, -(-entradas // max(1, capacidad)))

    # ---------------------------------------------------------------- salida
    def finalizar(self) -> PDFDocument:
        doc = PDFDocument(title=self.libro.titulo, author=self.libro.autor, page_size=self.tamano)
        todos = [self.paginas[0], self.paginas[1]] + self.indice_canvases + self.paginas[2:]
        for indice, canvas in enumerate(todos):
            if indice >= 1:
                # La portada cuenta como página 1 aunque no lleve número impreso.
                numero = str(indice + 1)
                canvas.text(MARGEN_IZQ, MARGEN_INF - 22, self.libro.titulo[:70], "F4", 8.4, (0.62, 0.65, 0.7))
                ancho_num = text_width(numero, "F2", 9)
                canvas.text(
                    (self.page_w - ancho_num) / 2, MARGEN_INF - 40, numero, "F2", 9, (0.45, 0.48, 0.53)
                )
            doc.add_page(canvas)
        return doc


def _texto_del_libro(libro: Libro) -> str:
    """Todo el texto que va a imprimirse, para comprobarlo antes de maquetar."""
    partes = [libro.titulo, libro.subtitulo, libro.ficha.get("autor", ""), libro.ficha.get("editorial", "")]
    partes.extend(c.get("titulo", "") + "\n" + c.get("cuerpo", "") for c in libro.capitulos)
    partes.extend([libro.glosario_md, libro.labs_md, libro.anexos_md, libro.fuentes_md])
    partes.extend(libro.advertencias)
    return "\n".join(partes)


def exportar_pdf(libro: Libro, destino: Path, tamano: str = "A4") -> dict[str, object]:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Las fuentes base-14 solo cubren WinAnsi. Antes de maquetar se comprueba
    # que no haya caracteres que se perderían por el camino.
    fuera_de_winansi = caracteres_no_winansi(_texto_del_libro(libro))
    if fuera_de_winansi:
        raise ErrorExportador(
            "El texto contiene caracteres que el PDF no puede representar: "
            + ", ".join(fuera_de_winansi)
            + ". Sustitúyelos (por ejemplo, por «...») antes de exportar."
        )
    m = Maquetador(libro=libro, tamano=tamano)
    m.portada()
    m.ficha_edicion()
    for capitulo in libro.capitulos:
        m.capitulo(capitulo)
    if libro.glosario_md.strip():
        m.apendice("Glosario", libro.glosario_md)
    if libro.labs_md.strip():
        m.apendice("Laboratorios", libro.labs_md)
    if libro.anexos_md.strip():
        m.apendice("Anexos", libro.anexos_md)
    if libro.fuentes:
        m.apendice("Fuentes consultadas", libro.fuentes_md)
    m.construir_indice()
    doc = m.finalizar()
    data = doc.build()
    destino.write_bytes(data)
    return {"tipo": "pdf", "ruta": str(destino), "bytes": len(data), "paginas": doc.page_count}
