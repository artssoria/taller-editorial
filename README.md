# Taller Editorial

Herramienta local para producir **libros técnicos** en HTML, EPUB y PDF, con un enfoque
pedagógico pensado para lectores con dificultades digitales.

Todo funciona en un equipo con **Python 3.11 o superior y nada más**: no hay dependencias,
no hay servicios externos y no se envía nada a ningún sitio. El programa se ejecuta en el
navegador, sobre un servidor local, y guarda cada proyecto en su propio repositorio Git.

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Licencia](https://img.shields.io/badge/licencia-MIT-green)
![Dependencias](https://img.shields.io/badge/dependencias-ninguna-brightgreen)

---

## Qué hace

1. **Prepara la ficha** del libro: título, público, tono, secciones pedagógicas obligatorias.
2. **Genera el temario** con un modelo de IA (o con el modo demostración, sin conexión).
3. **Redacta cada capítulo** con la misma plantilla estructural, de modo que todos los
   capítulos se puedan leer igual.
4. **Valida** el manuscrito: bloques pedagógicos obligatorios, citas con fuente real,
   marcadores pendientes, legibilidad y presupuesto de páginas.
5. **Registra las fuentes** consultadas y comprueba que ninguna cita apunta a un código inexistente.
6. **Revisa a mano** y aprueba cada capítulo. Sin aprobación no hay exportación.
7. **Exporta** a HTML (sitio + archivo único), EPUB 3 y PDF, todos desde el mismo contenido.

El libro piloto completo —*Inteligencia artificial e IA agéntica*, 10 capítulos, 6
laboratorios, 6 anexos, 13 fuentes y 97 páginas— viene incluido y se instala con un comando.

## Instalación

```bash
git clone https://github.com/artssoria/taller-editorial.git
cd taller-editorial
python3 run.py --instalar-demo
```

No hay nada que instalar. Si quieres usar un entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 run.py --instalar-demo
```

## Uso

```bash
python3 run.py                     # arranca la interfaz en http://localhost:8765
python3 run.py --puerto 9000       # en otro puerto
python3 run.py --sin-navegador     # no abre el navegador
python3 run.py --instalar-demo     # instala el libro piloto y las seis fichas
```

La interfaz web permite:

- crear proyectos y cargar la ficha en un formulario;
- generar el temario y redactar capítulos con el proveedor configurado;
- editar el capítulo en el navegador y guardar cada cambio;
- ver el informe de validación (errores y avisos por capítulo);
- aprobar o pedir cambios en cada capítulo;
- registrar fuentes y exportarlos a los tres formatos;
- descargar los archivos generados.

### Dónde se guardan los datos

Por defecto, en `~/TallerEditorial/`:

```
~/TallerEditorial/
  proyectos/
    ia-agentica/          <- cada proyecto es un repositorio Git propio
      ficha.json
      temario.json
      fuentes.json
      glosario.md
      cap/01-....md       <- un archivo por capítulo
      labs/               <- laboratorios
      anexos/             <- anexos imprimibles
      export/             <- HTML, EPUB y PDF generados
  config/
    proveedores.json      <- claves de API (permisos 600)
```

Cada etapa del proceso deja un commit en el repositorio del proyecto, así que siempre se
puede volver a una versión anterior del manuscrito.

Para usar otra ubicación:

```bash
export TALLER_HOME=/ruta/alternativa
python3 run.py
```

## Proveedores de IA

Se configuran desde la web (pestaña *Proveedores*). Las claves se guardan en
`~/TallerEditorial/config/provedores.json` con permisos de solo lectura para el usuario.

| Proveedor | Tipo | Notas |
| --- | --- | --- |
| OpenAI | Nube | Modelos GPT; clave `OPENAI_API_KEY` |
| Anthropic | Nube | Modelos Claude; clave `ANTHROPIC_API_KEY` |
| Gemini | Nube | Modelos Gemini; clave `GEMINI_API_KEY` |
| Ollama / LM Studio / vLLM | Local | Compatible con la API de OpenAI; sin clave |
| Demo | Sin conexión | Escribe un esqueleto con marcadores `[PENDIENTE]` |

El modo demo existe para probar el flujo completo sin gastar tokens ni enviar nada. Los
capítulos que genera llevan `[PENDIENTE]` y el validador los rechaza: es una señal de que
falta la redacción humana, no un error del programa.

## Las seis temáticas

`--instalar-demo` deja seis proyectos de ejemplo:

1. Ciberseguridad para hogares y negocios *(ficha)*
2. Inteligencia artificial e IA agéntica *(libro piloto completo)*
3. Reparación y detección temprana de impresoras *(ficha)*
4. Inglés técnico para programadores *(ficha)*
5. Edición y postproducción con inteligencia artificial *(ficha)*
6. Open source: la nueva ventana al software libre *(ficha)*

Las cinco fichas vienen con temario y fuentes sugeridas: se abren en la web y se
continúa con el flujo habitual. El sexto proyecto es el libro piloto, redactado y listo
para exportar.

## Estructura pedagógica

Todo capítulo debe tener estos bloques, en este orden:

| Bloque | Para qué sirve |
| --- | --- |
| Objetivos | Qué sabrá hacer el lector al terminar |
| En palabras simples | La idea central sin jerga |
| Cómo funciona | El mecanismo, en detalle |
| En la práctica | Cómo se hace, paso a paso |
| Errores frecuentes | Lo que suele salir mal y por qué |
| Si algo sale mal | Qué hacer cuando algo falla |
| Checklist | La lista para repasar |
| Práctica | Un ejercicio con material |
| Mini-test | Preguntas de repaso |
| Soluciones | Las respuestas del mini-test |

El validador comprueba que están todos, que ninguna cita apunta a una fuente inexistente y
que no quedan marcadores pendientes. La legibilidad se mide con el índice Fernández Huerta
sobre la prosa (sin listas, tablas ni bloques de código).

## La exportación está bloqueada hasta que el libro esté revisado

El botón de exportar no es un atajo: el motor comprueba dos cosas antes de escribir nada.

| Comprobación | Qué bloquea |
| --- | --- |
| La validación del proyecto sin errores | Un capítulo sin bloques pedagógicos, una cita huérfana, un `[PENDIENTE]` sin completar o texto corrupto (alfabetos ajenos, mezclas de idiomas) |
| Todos los capítulos en estado `aprobado` | Un capítulo que nadie ha revisado |

Si algo falla, el programa lo dice y no genera archivos. El estado de cada capítulo vive
en su propio archivo (`cap/<id>-<slug>.md`) y el historial de revisiones queda en
`estado.json`.

## Comprobaciones

```bash
# Suite de tests
python3 -m unittest discover -s tests -v

# Texto corrupto (mezclas de idiomas, alfabetos ajenos) en los manuscritos
python3 tools/lint_texto.py seed_data/libros/ia-agentica

# Estructura del PDF: páginas, índice y números de pie
python3 tools/verificar_pdf.py ~/TallerEditorial/proyectos/ia-agentica/export/ia-agentica.pdf
```

## Documentación

- [`docs/MANUAL.md`](docs/MANUAL.md) — guía de uso, paso a paso.
- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md) — cómo está construido el programa.
- [`docs/EDITORIAL.md`](docs/EDITORIAL.md) — el estilo de escritura y el método de verificación.
- [`docs/PROVEEDORES.md`](docs/PROVEEDORES.md) — cómo conectar cada proveedor de IA.

## Estructura del repositorio

```
taller/
  markup.py         Markdown -> AST (bloques) -> HTML y texto plano
  pdfcore.py        escritor de PDF 1.4 en Python puro
  pedagogy/         validaciones: bloques, legibilidad, citas, páginas
  providers.py      adaptadores OpenAI, Anthropic, Gemini, local y demo
  research.py       registro de fuentes, descarga y validación de citas
  project.py        un proyecto: archivos, capítulos, Git
  pipeline.py       las etapas: temario, redacción, validación, exportación
  textlint.py       detector de texto corrupto (lo usa la validación)
  exporters/        HTML, EPUB y PDF a partir del mismo modelo de libro
  web/              servidor HTTP y vistas
  seed.py           instalación del material de ejemplo
seed_data/          fichas temáticas y libro piloto
tools/              utilidades de comprobación
tests/              suite de tests
```

## Licencia

El código está bajo licencia MIT (ver [`LICENSE`](LICENSE)). El libro piloto se publica bajo
CC BY-NC-SA 4.0; su licencia concreta está en la ficha del proyecto.
