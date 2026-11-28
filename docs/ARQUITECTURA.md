# Arquitectura

Este documento explica cómo está construido Taller Editorial y por qué está hecho así.

---

## 1. La decisión que condiciona todo

**Solo biblioteca estándar de Python.**

El proyecto tiene que funcionar en el equipo del usuario, sin que el usuario tenga que
instalar nada, en un sistema donde no se puede garantizar la disponibilidad de ruedas
binarias para dependencias como `lxml` o `Pillow`, y sin depender de un navegador sin
interfaz ni de una instalación de Pandoc.

Eso significa escribir a mano tres cosas que normalmente se compran:

| Pieza | En lugar de |
| --- | --- |
| `taller/markup.py` | Un analizador de Markdown (`markdown`, `mistune`) |
| `taller/pdfcore.py` | Una biblioteca de PDF (`reportlab`, `weasyprint`) |
| `taller/exporters/epub_export.py` | Una biblioteca de EPUB (`ebooklib`) |

El coste es mantener ~1.500 líneas de código que no son del dominio del problema. El
beneficio es que el programa se instala con `git clone` y funciona.

Si algún día se decide añadir dependencias, el punto de entrada son las tres funciones
públicas de `taller/exporters/__init__.py`: `exportar_html`, `exportar_epub` y
`exportar_pdf`. El resto del programa no necesita saber cómo se genera cada formato.

---

## 2. El flujo de datos

```
                 ┌──────────────┐
   Markdown ───► │ markup.py    │ ───► AST de bloques
                 └──────────────┘        │
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
             blocks_to_html      blocks_to_plain_text   parse_markdown
                    │                    │                    │
                    ▼                    ▼                    ▼
              HTML / EPUB          PDF / validadores     EPUB / PDF
```

El punto central es `taller/markup.py`. Convierte Markdown en una lista de bloques
(`heading`, `paragraph`, `list`, `quote`, `code`, `table`, `hr`, `pagebreak`). A partir de
ahí, cada consumidor trabaja con esa estructura y no con el texto plano.

Esto tiene dos ventajas:

- **Una sola gramática.** El PDF, el HTML y el EPUB interpretan las tablas y las listas
  igual, porque interpretan el mismo AST.
- **Una validación honesta.** Los validadores trabajan sobre el mismo AST que los
  exportadores, así que lo que se valida es exactamente lo que se publica.

### El AST de bloques

```python
{"type": "heading", "level": 2, "inline": [{"text": "Objetivos", "bold": False}]}
{"type": "paragraph", "inline": [...]}
{"type": "list", "ordered": True, "items": [{"inline": [...], "children": [...]}]}
{"type": "table", "header": [...], "rows": [[...], ...]}
{"type": "code", "text": "..."}
```

El formato en línea (`bold`, `italic`, `code`, `link`) se guarda como una lista de
fragmentos con su estilo. `inline_to_text()` aplana esa lista y `blocks_to_html()` la
convierte en etiquetas.

---

## 3. Los módulos

| Módulo | Responsabilidad |
| --- | --- |
| `taller/markup.py` | Markdown → AST → HTML / texto |
| `taller/pdfcore.py` | Escritor PDF 1.4 (objetos, flujos, xref, fuentes base) |
| `taller/util.py` | Lectura y escritura de JSON, texto, Markdown plano |
| `taller/config.py` | Rutas del área de trabajo, variables de entorno |
| `taller/project.py` | Un proyecto: archivos, capítulos, estados, Git |
| `taller/providers.py` | Adaptadores de IA (OpenAI, Anthropic, Gemini, local, demo) |
| `taller/research.py` | Registro de fuentes, descarga con hash, validación de citas |
| `taller/pedagogy/` | Validadores: bloques, legibilidad, citas, páginas, glosario |
| `taller/prompts.py` (dentro de `pedagogy/`) | Las plantillas de IA para temario y capítulo |
| `taller/textlint.py` | Detector de texto corrupto (lo usa la validación) |
| `taller/exporters/` | El modelo de libro y los tres exportadores |
| `taller/pipeline.py` | Las etapas del proceso, en orden |
| `taller/gitutil.py` | Envoltorio de Git: init, commit, tag |
| `taller/seed.py` | Instalación del material de ejemplo |
| `taller/web/` | Servidor HTTP y vistas |

### La regla de dependencia

```
web  →  pipeline  →  project  →  markup / util
             ↓            ↓
        providers    research
             ↓
         pedagogy
```

- `markup.py` no depende de nada del proyecto.
- `pedagogy/` depende de `markup` y `research`, no al revés.
- `exporters/` depende de `markup`, `project` y `pdfcore`, no de `pipeline`.
- `pipeline.py` es el único que conoce el orden de las etapas.

Esta regla existe para que el validador no pueda importar el exportador: si lo hiciera,
sería fácil que validaran lo que ellos mismos producen.

---

## 4. El modelo de libro

`taller/exporters/model.py` define `Libro`, la estructura que consumen los tres
exportadores:

```python
@dataclass
class Libro:
    ficha: dict
    capitulos: list[dict]
    glosario_html: str
    glosario_md: str
    labs_html: str
    labs_md: str
    anexos_html: str
    anexos_md: str
    fuentes_md: str
    fuentes: list[dict]
```

`construir_libro(proyecto)` la rellena a partir de los archivos del proyecto. A partir de
ahí, cada exportador es una función pura: reciben un `Libro` y devuelven un diccionario con
la ruta y los metadatos de lo generado. No tocan el disco de entrada ni el estado global.

Esto permite probar los exportadores sin montar un proyecto: el test crea un `Proyecto`
temporal, le pone un capítulo y exporta.

---

## 5. El escritor de PDF

`taller/pdfcore.py` tiene dos piezas.

### `Canvas`

Acumula operadores de dibujo de una página:

```python
canvas = Canvas(595.28, 841.89)
canvas.text(64, 700, "Texto con acentos", "F4", 10.8, (0.1, 0.1, 0.1))
canvas.rect(64, 700, 100, 20, fill=(0.9, 0.9, 0.9))
```

Las coordenadas son puntos PDF (1/72 de pulgada), con el origen abajo a la izquierda.

### `PDFDocument`

Ensambla el archivo: objetos, páginas, fuentes, xref y `trailer`. Las fuentes son las
base-14 de PDF (Helvetica, Times, Courier), con codificación `WinAnsiEncoding`. Los anchos
de cada glifo están en tablas AFM incrustadas, porque hacen falta para justificar el texto
y partir líneas.

`text_width()` y `wrap_text()` son la base de la maquetación: sin anchos exactos, el
justificado y el salto de línea no funcionan.

### El maquetador

`taller/exporters/pdf_export.py` (`Maquetador`) convierte el AST en páginas:

- mantiene un cursor `y` y una lista de páginas;
- `asegurar(alto)` abre una página nueva si no queda sitio;
- cada tipo de bloque tiene su método (`heading`, `parrafo`, `lista`, `cita`, `codigo`,
  `tabla`);
- `toc` registra los títulos y la página donde caen.

El índice se dibuja **al final**, porque solo entonces se sabe cuántas páginas ocupa el
propio índice: cada entrada lleva `índice de página de contenido + páginas de índice`. Si
la estimación no cuadra, se vuelve a dibujar hasta que cuadra.

**Detalle que costó un error**: el número de página que se imprime en el pie es el índice
de la página dentro del archivo final (`indice + 1`), de modo que la portada cuenta como
página 1 aunque no lleve número. El índice usa la misma base. `tools/verificar_pdf.py`
comprueba que las dos coinciden.

---

## 6. La validación

`taller/pedagogy/__init__.py` agrupa los validadores. Todos devuelven el mismo formato:

```python
{"ok": bool, "errores": [...], "avisos": [...], ...}
```

### Los bloques pedagógicos

`BLOQUES_PEDAGOGICOS` declara, por tipo de libro, qué apartados son obligatorios. Un
apartado se detecta por su título, con sinónimos (`"Qué vas a aprender"` cuenta como
`"Objetivos"`).

### La legibilidad

Índice de Fernández Huerta:

```
L = índice de legibilidad sin ajuste
P = número de frases
S = número de sílabas
índice = 0.588 × L − 0.296 × P − 15.8
```

Se mide **solo la prosa**: las listas, las tablas y los bloques de código se excluyen,
porque miden la claridad del texto corrido, que es donde un lector con dificultades se
pierde. Las frases se cuentan por signo de puntuación.

El umbral (`NIVELES_LECTURA_MAX`) es un aviso, no un error: es una recomendación editorial,
no una regla objective.

### Las citas

`research.validar_citas()` busca el patrón `\[\s*(S-\s*\d{3,})\s*\]` (sin distinguir
mayúsculas y con espacios tolerados) y normaliza el código a mayúsculas antes de
compararlo con el registro. Una cita huérfana es un **error**: es una afirmación sin
respaldo.

### Los marcadores pendientes

Un `[PENDIENTE]` que ocupa el sitio del contenido es un error. Un `[PENDIENTE]` que se
menciona (va entrecomillado, o la frase anterior explica cómo escribirlo: «deja como
`[PENDIENTE]` hasta localizarla») no lo es. `marcadores_pendientes()` decide con esas dos
reglas, no con umbrales de longitud.

### El texto corrupto

`taller/textlint.py` busca tres cosas: alfabetos que no son latinos, palabras españolas
pegadas a otra palabra (`deQuatre`, `los附录`) y palabras en inglés dentro de la prosa.
Los dos primeros casos son **errores**; el tercero es un aviso.

El módulo está dentro del paquete porque la validación del proyecto lo usa: el texto
corrupto no llega a la exportación. `tools/lint_texto.py` es solo la línea de órdenes
para aplicarlo a un directorio entero.

### Los caracteres que el PDF no puede escribir

Las fuentes base-14 usan WinAnsi. `pdfcore.caracteres_no_winansi()` lista los caracteres
que no se pueden representar (un ideograma, un emoji), y el exportador de PDF se niega a
escribir si los hay, en lugar de sustituirlos por `?` en silencio. Las flechas y otros
símbolos con equivalente ASCII (`→` → `->`) sí se traducen al escribir.

### La puerta de la exportación

`pipeline.comprobar_exportacion()` es la barrera que convierte la regla del producto
("revisión humana obligatoria") en código: exige que la validación no tenga errores y que
todos los capítulos estén aprobados. `pipeline.exportar()` la llama antes de escribir
nada y, si falla, lanza `ErrorPipeline` con los motivos concretos.

---

## 7. El servidor web

`taller/web/server.py` usa `http.server.ThreadingHTTPServer`. Es deliberadamente
pequeño:

- una clase `Handler` con un `do_GET` y un `do_POST`;
- las rutas de la API devuelven JSON;
- el resto devuelve HTML generado con `taller/web/ui.py`;
- los archivos se sirven desde el directorio de exportación, con comprobación de que la
  ruta resuelta stays dentro del directorio permitido.

El servidor escucha solo en `127.0.0.1`. El programa escribe en disco y ejecuta Git, así
que exponerlo en red sin autenticación sería un problema de seguridad.

No hay CSRF tokens ni cookies de sesión porque no hay sesión: el estado vive en los
archivos del proyecto y cada petición lleva el identificador del proyecto en la ruta.

---

## 8. Los proveedores de IA

`taller/providers.py` define una interfaz común:

```python
class ProveedorBase:
    def chat(self, system, user, *, modelo=None, temperature=0.4,
             max_tokens=3000, json_mode=False) -> Respuesta
```

Cada proveedor concreto traduce esa llamada a su API. Las diferencias importantes:

| Proveedor | Detalle |
| --- | --- |
| OpenAI | Endpoint `/v1/chat/completions`, mensajes con rol |
| Anthropic | Endpoint `/v1/messages`, campo `system` aparte, `max_tokens` obligatorio |
| Gemini | Endpoint `generateContent`, contenido como lista de partes |
| Compatible (Ollama, LM Studio, vLLM) | Como OpenAI, con URL base configurable |
| Demo | Sin red: devuelve un esqueleto con `[PENDIENTE]` |

El proveedor devuelve siempre un `Respuesta` con el texto, el modelo usado, el proveedor y
el consumo de tokens, para poder registrar de qué modelo salió cada capítulo.

Los errores de red y de formato se traducen a `ErrorProveedor` con un mensaje accionable.

---

## 9. La persistencia

No hay base de datos. El estado está en los archivos, que además están versionados por
Git. Esto tiene dos ventajas:

- se puede mirar, editar y versionar el manuscrito con herramientas normales;
- no hay un esquema que mantener ni migraciones que ejecutar.

La estructura de un proyecto:

```
proyectos/<slug>/
  ficha.json          metadatos y estado editorial
  temario.json        módulos del libro
  fuentes.json        registro de fuentes
  estado.json         historial de revisiones (estado, nota, autor y fecha)
  cap/<id>-<slug>.md  manuscrito de cada capítulo, con el estado en la cabecera
  labs/*.md           laboratorios
  anexos/*.md         anexos imprimibles
  glosario.md         glosario en tabla Markdown
  export/             salidas generadas
```

El estado editorial de un capítulo (`borrador`, `en_revision`, `aprobado`,
`cambios_requeridos`) vive **en el propio archivo del capítulo**, en la cabecera entre
`---`:

```markdown
---
{
  "id": "01",
  "titulo": "La IA de hoy",
  "estado": "aprobado",
  "actualizado": "2026-01-01T10:00:00-03:00"
}
---
```

Así el archivo es autosuficiente (se puede leer, editar o versionar con cualquier
herramienta) y no hay dos sitios donde el estado pueda divergir. `estado.json` guarda el
historial: quién aprobó cada capítulo, cuándo y con qué nota.

Editar el contenido de un capítulo lo devuelve a `borrador`: una aprobación vale para el
texto que se revisó, no para el que viene después.

---

## 10. Las herramientas de comprobación

`tools/` contiene dos utilidades que no forman parte del programa, pero que sí son parte
del proyecto:

| Herramienta | Qué hace |
| --- | --- |
| `lint_texto.py` | Aplica el detector de texto corrupto (`taller/textlint.py`) a un directorio: alfabetos no latinos, palabras pegadas de dos idiomas, palabras inglesas sin justificar |
| `verificar_pdf.py` | Comprueba el PDF exportado: estructura, coherencia del índice con los pies de página, número de páginas |

`lint_texto.py` existe por una razón concreta: un modelo que no respeta el idioma devuelve
a veces mezclas que se ven como texto normal (`"Cómo se registra una fuente"` escrito con
un ideograma en medio). El error es invisible para quien ya sabe qué palabra esperaba y
evidente para el lector. Es exactamente el tipo de defecto que hay que cazar de forma
mecánica antes de que llegue a la revisión humana.

Por eso el detector vive en el paquete y no en `tools/`: la validación de cada proyecto lo
usa, de modo que el texto corrupto bloquea la exportación. El script de `tools/` es la
forma de aplicarlo a un directorio entero.

---

## 11. Cómo se prueba

`tests/test_taller.py` usa `unittest` de la biblioteca estándar y no toca la red ni el
disco del usuario: cada test trabaja en un directorio temporal.

Cobertura actual:

- el analizador de Markdown (encabezados, listas, tablas, escapado de HTML);
- la legibilidad y los validadores pedagógicos;
- el registro de fuentes y la validación de citas;
- el escritor de PDF (anchos, partición de líneas, estructura del archivo);
- los tres exportadores (HTML, EPUB y PDF) sobre un proyecto real de prueba;
- el pipeline completo (crear, generar, validar, exportar);
- los proveedores (configuración por defecto y modo demo);
- el material semilla: el libro piloto pasa la validación con cero errores.

El PDF se verifica con la misma lógica que `tools/verificar_pdf.py`: se comprueba que el
índice apunta a la página correcta de cada título.
