"""Tests del motor de Taller Editorial (solo biblioteca estándar).

Ejecución:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from taller import markup, pedagogy, pipeline, research, textlint  # noqa: E402
from taller.exporters import construir_libro, exportar_epub, exportar_html, exportar_pdf  # noqa: E402
from taller.pdfcore import PDFDocument, caracteres_no_winansi, text_width, wrap_text  # noqa: E402
from taller.project import Project  # noqa: E402
from taller.providers import DemoProvider, ProviderConfig, cargar_config  # noqa: E402
from taller.util import read_json, write_json  # noqa: E402

sys.path.insert(0, str(RAIZ / "tools"))
from verificar_pdf import extraer_paginas, texto_de_pagina, verificar as verificar_pdf  # noqa: E402

CAPITULO_EJEMPLO = """# Capítulo de prueba

## Objetivos

- Probar el validador pedagógico.
- Comprobar la citación de fuentes.

## En palabras simples

Un modelo de lenguaje es un becario rápido que recuerda muchísimo.

## Cómo funciona

1. Trocea el texto.
2. Predice el siguiente fragmento.

## En la práctica

1. Escribe la tarea en una frase.
2. Comprueba la fuente.

## Errores frecuentes

| Síntoma | Causa | Qué hacer |
| --- | --- | --- |
| Respuesta rara | Contexto lleno | Divide el material |

## Si algo sale mal

Reduce el alcance y vuelve a intentarlo.

## Checklist

- [ ] Tarea escrita en una frase.
- [ ] Fuente comprobada.

## Práctica

Escribe una instrucción completa para una tarea real.

## Mini-test

1. ¿Qué es un token?

### Soluciones

1. La unidad mínima de texto que procesa el modelo.
"""


class TestMarkup(unittest.TestCase):
    def test_encabezados_y_parrafos(self) -> None:
        bloques = markup.parse_markdown("# Título\n\nTexto con **negrita**.")
        self.assertEqual(bloques[0]["type"], "heading")
        self.assertEqual(bloques[0]["level"], 1)
        self.assertEqual(bloques[1]["type"], "paragraph")

    def test_listas_y_tabla(self) -> None:
        md = "1. Uno\n2. Dos\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n"
        bloques = markup.parse_markdown(md)
        tipos = [b["type"] for b in bloques]
        self.assertIn("list", tipos)
        self.assertIn("table", tipos)

    def test_html_escapa_contenido(self) -> None:
        html = markup.markdown_to_html("<script>alert(1)</script>")
        self.assertNotIn("<" + "script>", html)
        self.assertIn("&" + "lt;script" + "&" + "gt;", html)

    def test_texto_plano(self) -> None:
        texto = markup.blocks_to_plain_text(markup.parse_markdown(CAPITULO_EJEMPLO))
        self.assertIn("Checklist", texto)
        self.assertNotIn("**", texto)


class TestLegibilidad(unittest.TestCase):
    def test_texto_simple_es_mas_facil(self) -> None:
        simple = "El gato bebe agua. La casa es grande. Hoy hace sol."
        complejo = (
            "La implementación arquitectónica de la interfaz de programación de aplicaciones "
            "requiere la parametrizización exhaustiva de la documentación de referencia."
        )
        self.assertLess(
            pedagogy.analizar_legibilidad(simple)["indice"],
            pedagogy.analizar_legibilidad(complejo)["indice"],
        )

    def test_indice_es_numero(self) -> None:
        informe = pedagogy.analizar_legibilidad(CAPITULO_EJEMPLO)
        self.assertGreater(informe["indice"], 0)
        self.assertIn(informe["nivel"], {"muy fácil", "fácil", "aceptable", "difícil", "muy difícil"})


class TestValidadores(unittest.TestCase):
    def setUp(self) -> None:
        self.fuentes = [{"id": "S-001", "titulo": "Fuente de prueba", "url": "https://ejemplo.test"}]

    def test_detecta_bloques_faltantes(self) -> None:
        informe = pedagogy.validar_capitulo("## Objetivos\n\n- algo", tipo="mixto", fuentes=self.fuentes)
        self.assertFalse(informe["ok"])
        self.assertIn("Faltan bloques pedagógicos", " ".join(informe["errores"]))

    def test_cita_huerfana_es_error(self) -> None:
        cuerpo = CAPITULO_EJEMPLO + "\n\nFuente [S-999]."
        informe = pedagogy.validar_capitulo(cuerpo, tipo="mixto", fuentes=self.fuentes)
        self.assertFalse(informe["ok"])
        self.assertTrue(any("huerfanas" in e or "sin fuente" in e for e in informe["errores"]))

    def test_capitulo_completo_pasa(self) -> None:
        cuerpo = CAPITULO_EJEMPLO + "\n\nFuente [S-001]."
        informe = pedagogy.validar_capitulo(cuerpo, tipo="mixto", fuentes=self.fuentes)
        self.assertEqual(informe["errores"], [])

    def test_pendiente_es_error(self) -> None:
        cuerpo = CAPITULO_EJEMPLO.replace("Probar el validador", "[PENDIENTE]")
        informe = pedagogy.validar_capitulo(cuerpo, tipo="mixto", fuentes=self.fuentes)
        self.assertTrue(any("PENDIENTE" in e for e in informe["errores"]))

    def test_presupuesto_paginas(self) -> None:
        presupuesto = pedagogy.presupuesto_paginas(30_000, objetivo=100)
        self.assertIn(presupuesto["estado"], {"en rango", "por debajo", "por encima"})

    def test_una_mencion_de_pendiente_no_es_error(self) -> None:
        cuerpo = CAPITULO_EJEMPLO + '\n\nSi falta el dato, escribe "[PENDIENTE]" en el registro.'
        informe = pedagogy.validar_capitulo(cuerpo, tipo="mixto", fuentes=self.fuentes)
        self.assertFalse(any("PENDIENTE" in e for e in informe["errores"]))

    def test_un_pendiente_aislado_es_error(self) -> None:
        cuerpo = CAPITULO_EJEMPLO + "\n\n## Casos\n\n[PENDIENTE] Explica el caso."
        informe = pedagogy.validar_capitulo(cuerpo, tipo="mixto", fuentes=self.fuentes)
        self.assertTrue(any("PENDIENTE" in e for e in informe["errores"]))


class TestResearch(unittest.TestCase):
    def test_ids_siguientes(self) -> None:
        fuentes = [{"id": "S-001"}, {"id": "S-007"}]
        self.assertEqual(research.siguiente_id(fuentes), "S-008")

    def test_validar_citas(self) -> None:
        fuentes = [{"id": "S-001"}]
        resultado = research.validar_citas("texto [S-001] y [S-002]", fuentes)
        self.assertFalse(resultado["ok"])
        self.assertEqual(resultado["huerfanas"], ["S-002"])

    def test_cita_en_minusculas_o_con_espacios(self) -> None:
        fuentes = [{"id": "S-001"}]
        for texto in ("texto [s-001]", "texto [ S-001 ]", "texto [s- 001]"):
            resultado = research.validar_citas(texto, fuentes)
            self.assertTrue(resultado["ok"], f"{texto} -> {resultado}")
            self.assertEqual(resultado["citas"], ["S-001"])

    def test_cita_huerfana_en_minusculas(self) -> None:
        fuentes = [{"id": "S-001"}]
        resultado = research.validar_citas("texto [s-999]", fuentes)
        self.assertFalse(resultado["ok"])
        self.assertEqual(resultado["huerfanas"], ["S-999"])


class TestPdfCore(unittest.TestCase):
    def test_ancho_de_texto(self) -> None:
        self.assertGreater(text_width("hola", "F1", 12), 0)
        self.assertAlmostEqual(text_width("", "F1", 12), 0)

    def test_wrap_respeta_ancho(self) -> None:
        lineas = wrap_text("palabra " * 40, "F4", 11, 200)
        for linea in lineas:
            self.assertLessEqual(text_width(linea, "F4", 11), 200 + 1)

    def test_pdf_genera_estructura_valida(self) -> None:
        from taller.pdfcore import Canvas

        doc = PDFDocument(title="Prueba", author="Taller")
        canvas = Canvas(doc.page_width, doc.page_height)
        canvas.text(50, 700, "Texto con acentos: áéíóúñ ¿¡")
        doc.add_page(canvas)
        data = doc.build()
        self.assertTrue(data.startswith(b"%PDF-1.4"))
        self.assertIn(b"%%EOF", data)
        self.assertIn(b"/Type /Catalog", data)

    def test_caracteres_no_winansi(self) -> None:
        self.assertEqual(caracteres_no_winansi("Texto normal con acentos: áéíóúñ"), [])
        self.assertTrue(caracteres_no_winansi("注册"))
        # Las flechas tienen traducción ASCII: no bloquean la exportación.
        self.assertEqual(caracteres_no_winansi("a → b"), [])


class TestExportadores(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.proyecto = Project(self.raiz / "libro")
        self.proyecto.guardar_ficha(
            {
                "titulo": "Libro de prueba",
                "subtitulo": "Subtítulo",
                "autor": "Autora",
                "tipo": "mixto",
                "idioma": "es",
                "descripcion": "Descripción del libro.",
            }
        )
        self.proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        self.proyecto.guardar_glosario("| Término | Definición |\n| --- | --- |\n| Token | Unidad de texto. |\n")
        (self.proyecto.labs_dir).mkdir(parents=True, exist_ok=True)
        (self.proyecto.labs_dir / "01-prueba.md").write_text("Contenido del laboratorio.", encoding="utf-8")
        (self.proyecto.anexos_dir).mkdir(parents=True, exist_ok=True)
        (self.proyecto.anexos_dir / "A-plantilla.md").write_text("Contenido del anexo.", encoding="utf-8")
        self.proyecto.guardar_fuentes(
            [{"id": "S-001", "titulo": "Fuente", "url": "https://ejemplo.test", "editor": "Org", "fecha_publicacion": "2026"}]
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_modelo_libro(self) -> None:
        libro = construir_libro(self.proyecto)
        self.assertEqual(len(libro.capitulos), 1)
        self.assertIn("Término", libro.glosario_md)
        self.assertTrue(libro.fuentes_md)
        self.assertIn("Contenido del anexo", libro.anexos_md)
        self.assertIn("Contenido del laboratorio", libro.labs_md)

    def test_exportar_html(self) -> None:
        libro = construir_libro(self.proyecto)
        resultado = exportar_html(libro, self.raiz / "html")
        self.assertTrue((self.raiz / "html" / "index.html").exists())
        self.assertTrue((self.raiz / "html" / "capitulos" / "01.html").exists())
        self.assertTrue((self.raiz / "html" / "libro-completo.html").exists())
        self.assertTrue((self.raiz / "html" / "anexos.html").exists())
        self.assertIn("tipo", resultado)

    def test_html_completo_incluye_todas_las_partes(self) -> None:
        libro = construir_libro(self.proyecto)
        exportar_html(libro, self.raiz / "html")
        completo = (self.raiz / "html" / "libro-completo.html").read_text(encoding="utf-8")
        self.assertIn("Capítulo uno", completo)
        self.assertIn("Contenido del anexo", completo)
        self.assertIn("Contenido del laboratorio", completo)
        self.assertIn("Fuentes consultadas", completo)
        self.assertIn("Glosario", completo)

    def test_exportar_epub(self) -> None:
        libro = construir_libro(self.proyecto)
        destino = self.raiz / "libro.epub"
        resultado = exportar_epub(libro, destino)
        self.assertTrue(destino.exists())
        with zipfile.ZipFile(destino) as zf:
            nombres = zf.namelist()
            self.assertIn("mimetype", nombres)
            self.assertIn("OEBPS/package.opf", nombres)
            self.assertIn("OEBPS/nav.xhtml", nombres)
            self.assertIn("OEBPS/anexos.xhtml", nombres)
            self.assertEqual(zf.read("mimetype"), b"application/epub+zip")
        self.assertGreater(resultado["bytes"], 0)

    def test_exportar_pdf(self) -> None:
        libro = construir_libro(self.proyecto)
        destino = self.raiz / "libro.pdf"
        resultado = exportar_pdf(libro, destino)
        self.assertTrue(destino.exists())
        data = destino.read_bytes()
        self.assertTrue(data.startswith(b"%PDF"))
        self.assertGreater(resultado["paginas"], 2)

    def test_pdf_pasa_el_verificador(self) -> None:
        libro = construir_libro(self.proyecto)
        destino = self.raiz / "libro.pdf"
        exportar_pdf(libro, destino)
        informe = verificar_pdf(destino.read_bytes())
        self.assertTrue(informe["ok"], f"Problemas: {informe['problemas']}")

    def test_pdf_incluye_titulo_de_capitulo(self) -> None:
        libro = construir_libro(self.proyecto)
        destino = self.raiz / "libro.pdf"
        exportar_pdf(libro, destino)
        paginas = extraer_paginas(destino.read_bytes())
        textos = [texto_de_pagina(pagina) for pagina in paginas]
        self.assertTrue(any("Capítulo uno" in texto for texto in textos))

    def test_exportar_libro_completo(self) -> None:
        from taller.exporters import exportar_libro

        resultado = exportar_libro(self.proyecto, ["html", "epub", "pdf"], self.raiz / "export")
        self.assertEqual(set(resultado["formatos"]), {"html", "epub", "pdf"})

    def test_el_pdf_avisa_de_caracteres_no_representables(self) -> None:
        from taller.exporters import ErrorExportador

        self.proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO + "\n\n注册 un dato.")
        libro = construir_libro(self.proyecto)
        with self.assertRaises(ErrorExportador) as contexto:
            exportar_pdf(libro, self.raiz / "libro.pdf")
        self.assertIn("no puede representar", str(contexto.exception))

    def test_las_flechas_se_traducen_en_el_pdf(self) -> None:
        self.proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO + "\n\nDe A → B.")
        libro = construir_libro(self.proyecto)
        destino = self.raiz / "libro.pdf"
        exportar_pdf(libro, destino)
        paginas = extraer_paginas(destino.read_bytes())
        textos = " ".join(texto_de_pagina(pagina) for pagina in paginas)
        self.assertIn("->", textos)


class TestPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        write_json(self.home / "config" / "proveedores.json", {"activo": "demo", "proveedores": {}})

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_crear_proyecto_inicializa_git(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        self.assertTrue(proyecto.existe())
        self.assertTrue((proyecto.root / ".git").exists())
        self.assertEqual(len(pipeline.listar_proyectos(self.home)), 1)

    def test_el_slug_de_la_ficha_manda(self) -> None:
        proyecto = pipeline.crear_proyecto(
            self.home, {"titulo": "Reparación de impresoras", "slug": "impresoras", "tipo": "mixto"}
        )
        self.assertEqual(proyecto.root.name, "impresoras")

    def test_slug_repetido_no_sobrescribe(self) -> None:
        primero = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        segundo = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        self.assertNotEqual(primero.root.name, segundo.root.name)
        self.assertTrue(primero.existe())
        self.assertTrue(segundo.existe())

    def test_generar_temario_con_demo(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        provider = DemoProvider(ProviderConfig(nombre="demo"))
        temario = pipeline.generar_temario(proyecto, provider, num_modulos=3)
        self.assertEqual(len(temario["modulos"]), 3)

    def test_validar_proyecto_detecta_errores(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo", "Texto sin estructura pedagógica.")
        informe = pipeline.validar_proyecto(proyecto)
        self.assertFalse(informe["ok"])
        self.assertGreater(informe["errores"], 0)

    def test_exportar_proyecto(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        proyecto.set_capitulo_estado("01", "aprobado")
        resultado = pipeline.exportar(proyecto, ["html", "pdf"])
        self.assertIn("pdf", resultado["formatos"])

    def test_no_se_exporta_sin_aprobacion(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        with self.assertRaises(pipeline.ErrorPipeline) as contexto:
            pipeline.exportar(proyecto, ["pdf"])
        self.assertIn("sin aprobar", str(contexto.exception))

    def test_no_se_exporta_con_errores_de_validacion(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", "Texto sin estructura pedagógica.")
        proyecto.set_capitulo_estado("01", "aprobado")
        with self.assertRaises(pipeline.ErrorPipeline) as contexto:
            pipeline.exportar(proyecto, ["pdf"])
        self.assertIn("validación", str(contexto.exception))

    def test_el_estado_del_capitulo_va_en_el_archivo(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        proyecto.set_capitulo_estado("01", "aprobado", nota="Revisado")
        capitulo = proyecto.capitulo("01")
        self.assertEqual(capitulo.estado, "aprobado")
        self.assertIn('"estado": "aprobado"', capitulo.ruta.read_text(encoding="utf-8"))
        self.assertEqual(proyecto.resumen()["aprobados"], 1)
        # Editar el texto invalida la aprobación: el contenido vuelve a revisión.
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO + "\n\nMás texto.")
        self.assertEqual(proyecto.capitulo("01").estado, "borrador")

    def test_el_historial_de_revision_se_guarda(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        proyecto.set_capitulo_estado("01", "en_revision", nota="Primera pasada")
        proyecto.set_capitulo_estado("01", "aprobado", nota="Listo")
        historial = proyecto.estado()["capitulos"]["01"]["historial"]
        self.assertEqual([h["estado"] for h in historial], ["en_revision", "aprobado"])

    def test_texto_corrupto_bloquea_la_validacion(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO + "\n\nCómo se registra 登记.")
        informe = pipeline.validar_proyecto(proyecto)
        self.assertFalse(informe["ok"])
        self.assertTrue(any("Texto corrupto" in e for e in informe["capitulos"][0]["errores"]))


class TestProviders(unittest.TestCase):
    def test_config_por_defecto(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = cargar_config(Path(tmp))
            self.assertIn("openai", config["proveedores"])
            self.assertIn("demo", config["proveedores"])

    def test_demo_devuelve_esqueleto(self) -> None:
        provider = DemoProvider(ProviderConfig(nombre="demo"))
        respuesta = provider.chat("sistema", "titulo: Prueba\nsecciones:\n- Uno\n- Dos")
        self.assertIn("# Prueba", respuesta.texto)
        self.assertIn("[PENDIENTE]", respuesta.texto)

    def test_reintenta_los_errores_transitorios(self) -> None:
        import urllib.error

        from taller import providers

        class Respuesta:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b'{"ok": true}'

        class Error429(urllib.error.HTTPError):
            def __init__(self):
                super().__init__("http://ejemplo.test", 429, "Too Many Requests", {}, None)

            def read(self):
                return b"demasiado ritmo"

        intentos = {"n": 0}

        def urlopen_falso(_request, timeout=None):
            intentos["n"] += 1
            if intentos["n"] < 3:
                error = Error429()
                self.addCleanup(error.close)
                raise error
            return Respuesta()

        original_urlopen = providers.urllib.request.urlopen
        original_sleep = providers.time.sleep
        providers.urllib.request.urlopen = urlopen_falso
        providers.time.sleep = lambda _segundos: None
        try:
            resultado = providers._post_json("http://ejemplo.test", {}, {}, intentos=3)
        finally:
            providers.urllib.request.urlopen = original_urlopen
            providers.time.sleep = original_sleep
        self.assertEqual(intentos["n"], 3)
        self.assertEqual(resultado, {"ok": True})

    def test_no_reintenta_un_error_definitivo(self) -> None:
        import urllib.error

        from taller import providers

        class Error401(urllib.error.HTTPError):
            def __init__(self):
                super().__init__("http://ejemplo.test", 401, "Unauthorized", {}, None)

            def read(self):
                return b"clave incorrecta"

        intentos = {"n": 0}

        def urlopen_falso(_request, timeout=None):
            intentos["n"] += 1
            error = Error401()
            self.addCleanup(error.close)
            raise error

        original_urlopen = providers.urllib.request.urlopen
        original_sleep = providers.time.sleep
        providers.urllib.request.urlopen = urlopen_falso
        providers.time.sleep = lambda _segundos: None
        try:
            with self.assertRaises(providers.ProviderError):
                providers._post_json("http://ejemplo.test", {}, {}, intentos=3)
        finally:
            providers.urllib.request.urlopen = original_urlopen
            providers.time.sleep = original_sleep
        self.assertEqual(intentos["n"], 1)


class TestWeb(unittest.TestCase):
    """El servidor local: rutas, códigos de estado y descargas."""

    @classmethod
    def setUpClass(cls) -> None:
        import threading
        from http.server import ThreadingHTTPServer

        from taller.config import Settings
        from taller.web.server import Handler

        cls.tmp = tempfile.TemporaryDirectory()
        cls.home = Path(cls.tmp.name)
        write_json(cls.home / "config" / "proveedores.json", {"activo": "demo", "proveedores": {}})
        cls.settings = Settings(home=cls.home, host="127.0.0.1", port=0, open_browser=False)
        cls.settings.ensure_dirs()
        Handler.settings = cls.settings
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.hilo = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.tmp.cleanup()

    def _peticion(self, ruta: str, metodo: str = "GET") -> tuple[int, bytes]:
        import urllib.error
        import urllib.request

        peticion = urllib.request.Request(self.url + ruta, method=metodo)
        try:
            with urllib.request.urlopen(peticion, timeout=10) as respuesta:
                return respuesta.status, respuesta.read()
        except urllib.error.HTTPError as exc:
            with exc:
                return exc.code, exc.read()

    def test_inicio_responde_html(self) -> None:
        estado, cuerpo = self._peticion("/")
        self.assertEqual(estado, 200)
        self.assertIn(b"Taller Editorial", cuerpo)

    def test_api_proyectos_devuelve_json(self) -> None:
        import json

        estado, cuerpo = self._peticion("/api/proyectos")
        self.assertEqual(estado, 200)
        self.assertIsInstance(json.loads(cuerpo), list)

    def test_proyecto_inexistente_devuelve_404(self) -> None:
        estado, _ = self._peticion("/api/proyecto/no-existe")
        self.assertEqual(estado, 404)

    def test_ruta_desconocida_devuelve_404(self) -> None:
        estado, _ = self._peticion("/ruta/que/no/existe")
        self.assertEqual(estado, 404)

    def test_exportar_y_descargar(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Mi libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        proyecto.set_capitulo_estado("01", "aprobado")
        pipeline.exportar(proyecto, ["html", "pdf"])
        estado, cuerpo = self._peticion(f"/descargar/{proyecto.root.name}/mi-libro.pdf")
        self.assertEqual(estado, 200)
        self.assertTrue(cuerpo.startswith(b"%PDF"))

    def test_descarga_de_html_zip(self) -> None:
        import io
        import zipfile

        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Otro libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        proyecto.set_capitulo_estado("01", "aprobado")
        pipeline.exportar(proyecto, ["html"])
        estado, cuerpo = self._peticion(f"/descargar/{proyecto.root.name}/html.zip")
        self.assertEqual(estado, 200)
        with zipfile.ZipFile(io.BytesIO(cuerpo)) as archivo:
            self.assertIn("html/libro-completo.html", archivo.namelist())

    def test_no_se_puede_salir_del_directorio_de_exportacion(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Tercer libro", "tipo": "mixto"})
        estado, _ = self._peticion(f"/descargar/{proyecto.root.name}/..%2F..%2Fficha.json")
        self.assertEqual(estado, 404)

    def test_exportar_sin_aprobacion_muestra_el_motivo(self) -> None:
        proyecto = pipeline.crear_proyecto(self.home, {"titulo": "Cuarto libro", "tipo": "mixto"})
        proyecto.guardar_capitulo("01", "Capítulo uno", CAPITULO_EJEMPLO)
        estado, cuerpo = self._peticion(f"/proyecto/{proyecto.root.name}/exportar", "POST")
        self.assertEqual(estado, 200)
        texto = cuerpo.decode("utf-8", "replace")
        self.assertIn("Capítulos sin aprobar", texto)
        self.assertFalse((proyecto.export_dir / f"{proyecto.root.name}.pdf").exists())


class TestLintTexto(unittest.TestCase):
    """El detector de texto corrupto tiene que ser útil sin ser ruidoso."""

    def test_detecta_alfabeto_no_latino(self) -> None:
        problemas = textlint.revisar_texto("Cómo se registra una fuente 登记\n", "x.md")
        self.assertTrue(any(p["tipo"] == "alfabeto-no-latino" for p in problemas))

    def test_detecta_palabra_pegada(self) -> None:
        problemas = textlint.revisar_texto("La prevención es la que se第六章 en el anexo.\n", "x.md")
        self.assertTrue(any(p["tipo"] == "palabra-pegada" for p in problemas))

    def test_no_marca_texto_normal(self) -> None:
        texto = (
            "Las señales aparecen antes del incidente. "
            "Este anexo recoge las plantillas y las señales del sistema. "
            "El ESD protege el cabezal y `en_revision` es un estado. "
        )
        problemas = textlint.revisar_texto(texto, "x.md")
        self.assertEqual([p for p in problemas if p["nivel"] == "error"], [])

    def test_avisa_de_palabras_inglesas(self) -> None:
        problemas = textlint.revisar_texto("Este design es muy good para este caso.\n", "x.md")
        self.assertTrue(any(p["tipo"] == "palabra-inglesa" for p in problemas))

    def test_detecta_ingles_con_terminacion_espanola(self) -> None:
        problemas = textlint.revisar_texto("Sabe responder almosto cualquier pregunta.\n", "x.md")
        self.assertTrue(any(p["tipo"] == "palabra-inglesa" for p in problemas))

    def test_revisa_las_tablas_del_glosario(self) -> None:
        problemas = textlint.revisar_texto("| LLM | Modelo trained para predecir texto. |\n", "x.md")
        self.assertTrue(any(p["tipo"] == "palabra-inglesa" for p in problemas))

    def test_no_marca_los_titulos_de_las_fuentes(self) -> None:
        linea = "| S-009 | Content Authenticity Initiative: How it works | CAI | 2025 |"
        problemas = textlint.revisar_texto(linea + "\n", "x.md")
        self.assertEqual([p for p in problemas if p["nivel"] == "error"], [])


class TestProveedores(unittest.TestCase):
    def test_el_demo_usa_los_bloques_canonicos(self) -> None:
        from taller.pedagogy.prompts import prompt_capitulo

        modulo = {
            "id": "01",
            "titulo": "Qué es la IA",
            "resumen": "Resumen",
            "objetivos": ["Objetivo"],
            "secciones": [],
            "practica": "Práctica",
        }
        prompt = prompt_capitulo({"titulo": "Libro", "tipo": "mixto"}, modulo, [], "", "mixto")
        respuesta = DemoProvider(ProviderConfig(nombre="demo")).chat("sistema", prompt)
        bloques = pedagogy.bloques_presentes(respuesta.texto)
        for requerido in ("objetivos", "en palabras simples", "cómo funciona", "en la práctica",
                          "errores frecuentes", "checklist", "práctica", "mini-test"):
            self.assertIn(requerido, bloques, f"Falta el bloque {requerido}")
        # Lo que falta es la redacción, no la estructura: eso lo marca el validador.
        informe = pedagogy.validar_capitulo(respuesta.texto, tipo="mixto", fuentes=[])
        self.assertFalse(any("Faltan bloques" in e for e in informe["errores"]))

    def test_el_demo_devuelve_el_titulo_del_modulo(self) -> None:
        from taller.pedagogy.prompts import prompt_capitulo

        modulo = {"id": "01", "titulo": "Qué es la IA", "resumen": "", "objetivos": [], "secciones": []}
        prompt = prompt_capitulo({"titulo": "Libro", "tipo": "mixto"}, modulo, [], "", "mixto")
        respuesta = DemoProvider(ProviderConfig(nombre="demo")).chat("sistema", prompt)
        self.assertTrue(respuesta.texto.startswith("# Qué es la IA"))


class TestSemilla(unittest.TestCase):
    def test_libro_piloto_es_valido(self) -> None:
        from taller.seed import instalar_libro_piloto

        with tempfile.TemporaryDirectory() as tmp:
            proyecto = instalar_libro_piloto(Path(tmp))
            self.assertEqual(len(proyecto.capitulos()), 10)
            informe = pipeline.validar_proyecto(proyecto)
            self.assertEqual(informe["errores"], 0, f"Errores: {informe['errores']}")

    def test_libro_piloto_no_tiene_texto_corrupto(self) -> None:
        from taller.seed import instalar_libro_piloto

        with tempfile.TemporaryDirectory() as tmp:
            proyecto = instalar_libro_piloto(Path(tmp))
            for archivo in sorted(proyecto.root.rglob("*.md")):
                problemas = textlint.revisar_texto(archivo.read_text(encoding="utf-8"), str(archivo))
                errores = [p for p in problemas if p["nivel"] == "error"]
                self.assertEqual(errores, [], f"{archivo.name}: {errores}")

    def test_libro_piloto_se_exporta_y_pasa_el_verificador(self) -> None:
        from taller.seed import instalar_libro_piloto

        with tempfile.TemporaryDirectory() as tmp:
            proyecto = instalar_libro_piloto(Path(tmp))
            resultado = pipeline.exportar(proyecto, ["html", "epub", "pdf"])
            pdf = Path(resultado["formatos"]["pdf"]["ruta"])
            informe = verificar_pdf(pdf.read_bytes())
            self.assertTrue(informe["ok"], f"Problemas: {informe['problemas']}")
            self.assertGreater(resultado["formatos"]["pdf"]["paginas"], 80)

    def test_el_libro_piloto_viene_aprobado(self) -> None:
        from taller.seed import instalar_libro_piloto

        with tempfile.TemporaryDirectory() as tmp:
            proyecto = instalar_libro_piloto(Path(tmp))
            self.assertEqual(proyecto.resumen()["aprobados"], 10)
            comprobacion = pipeline.comprobar_exportacion(proyecto)
            self.assertTrue(comprobacion["ok"], f"Problemas: {comprobacion['problemas']}")

    def test_fichas_sinilla(self) -> None:
        from taller.seed import listar_fichas

        fichas = listar_fichas()
        self.assertGreaterEqual(len(fichas), 6)
        for ficha in fichas:
            self.assertIn("titulo", ficha)
            self.assertIn("temario", ficha)


if __name__ == "__main__":
    unittest.main(verbosity=2)
