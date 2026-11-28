# Manual de uso

Este manual explica, paso a paso, cómo se usa Taller Editorial. Está pensado para alguien
que abre el programa por primera vez.

---

## 1. Antes de empezar

### Requisitos

- Python 3.11 o superior.
- Un navegador web (cualquiera moderno).
- Opcional: las credenciales de un proveedor de IA.

No hace falta instalar nada más. No hay dependencias, ni bases de datos, ni servicios que
arrancar.

### Instalar el material de ejemplo

```bash
python3 run.py --instalar-demo
```

Esto deja seis proyectos de ejemplo:

- el **libro piloto** *Inteligencia artificial e IA agéntica*, completo y listo para exportar;
- las **cinco fichas temáticas** restantes (ciberseguridad, impresoras, inglés técnico,
  edición con IA y open source), cada una con temario y fuentes sugeridas, listas para
  generar capítulos con un proveedor de IA.

### Arrancar

```bash
python3 run.py
```

Se abre el navegador en `http://localhost:8765`. Si no quieres que se abra:

```bash
python3 run.py --sin-navegador
```

El programa solo escucha en `127.0.0.1`: no es accesible desde la red. Eso es deliberado,
porque el programa escribe en disco y ejecuta comandos de Git.

---

## 2. El recorrido de un libro

El flujo tiene siete etapas. Ninguna se salta: el programa no exporta un libro que no haya
pasado por la validación y la revisión humana.

```
ficha → temario → capítulos → validación → revisión → aprobación → exportación
```

### Etapa 1. La ficha

La ficha describe el libro antes de escribirlo:

| Campo | Para qué sirve |
| --- | --- |
| Título y subtítulo | Cómo se presenta en portada e índice |
| Autor y editorial | Quién responde del contenido |
| Tipo | `tutorial`, `referencia` o `mixto`. Decide qué bloques pedagógicos son obligatorios |
| Idioma | Se usa en la portada y en los metadatos del EPUB |
| Público objetivo | Lo orientas al panel *En palabras simples* |
| Tono | Formal, cercano, técnico... |
| Objetivos del libro | Se comprueban al final, capítulo a capítulo |
| Advertencias de seguridad | Aparece en la ficha de edición del PDF |

### Etapa 2. El temario

El temario son los módulos del libro, en orden. Puedes generarlo con la IA (pestaña
*Proveedores*) o escribirlo a mano en el editor.

Cada módulo tiene: título, resumen, objetivos, secciones y una idea de práctica.

### Etapa 3. Los capítulos

Para cada módulo del temario, el programa redacta un capítulo con la plantilla
pedagógica. El botón *Redactar* llama al proveedor configurado; después se edita el texto
en el navegador y se guarda.

**El modo demostración** escribe un esqueleto con marcadores `[PENDIENTE]`. Es lo que se
usa para probar el programa sin gastar tokens. El validador rechaza esos capítulos, que
es lo correcto: el marcador avisa de que falta la redacción.

### Etapa 4. La validación

El informe de validación comprueba, por capítulo:

| Comprobación | Bloquea la exportación |
| --- | --- |
| Faltan bloques pedagógicos obligatorios | Sí |
| Cita a una fuente que no está en el registro | Sí |
| Marcadores `[PENDIENTE]` sin completar | Sí |
| Texto corrupto (alfabetos ajenos, palabras pegadas de dos idiomas) | Sí |
| Glosario sin entradas | Sí |
| Capítulo demasiado corto o demasiado largo | No, aviso |
| Índice de legibilidad por encima del límite | No, aviso |
| Sección con demasiadas palabras | No, aviso |
| Frases de más de 32 palabras | No, aviso |
| Términos técnicos sin definir en el glosario | No, aviso |
| Palabra en inglés dentro de la prosa | No, aviso |
| Caracteres que el PDF no puede representar | No, aviso (sí bloquea la exportación del PDF) |

La diferencia entre error y aviso es deliberada: el error es un defecto objetivo; el aviso
es una recomendación que el editor puede rechazar con una razón.

Un `[PENDIENTE]` solo cuenta como error cuando ocupa el sitio del contenido. Si el texto
habla del marcador (por ejemplo, «escribe "[PENDIENTE]" donde falte el dato»), es una
mención y no un error.

### Etapa 5. Las fuentes

Las fuentes se registran con un código (`S-001`, `S-002`...), un título, un editor, una
fecha y una URL. En el texto del capítulo, la cita se escribe `[S-001]`. Se aceptan
minúsculas y espacios (`[s-001]`, `[ S-001 ]`): el código se normaliza antes de
comprobarlo, así que un error de formato no esconde una cita huérfana.

El programa comprueba que ninguna cita apunta a un código inexistente. Es la comprobación
mecánica más importante: una cita huérfana es una afirmación sin respaldo.

### Etapa 6. La revisión

Cada capítulo se aprueba o se devuelve con una nota. Mientras un capítulo no está
aprobado, el botón *Exportar* avisa y no genera nada.

El estado de cada capítulo vive en el propio archivo del capítulo
(`cap/<id>-<slug>.md`, en la cabecera entre `---`), de modo que el archivo es
autosuficiente. El historial de revisiones (quién aprobó, cuándo y con qué nota) queda en
`estado.json`, y cada cambio queda además en el historial de Git.

Editar un capítulo aprobado lo devuelve a revisión: el contenido cambió después de la
aprobación, así que hay que volver a mirarlo.

### Etapa 7. La exportación

Antes de exportar se comprueba que la validación no tenga errores y que todos los
capítulos estén aprobados. Si algo falla, el programa lo dice y no escribe nada.

Se pueden exportar los tres formatos a la vez:

| Formato | Qué produce |
| --- | --- |
| HTML | Un sitio (portada, índice, un archivo por capítulo, glosario, fuentes) y `libro-completo.html`, un archivo único |
| EPUB | EPUB 3 con `nav.xhtml` y `toc.ncx`, compatible con lectores de ebooks |
| PDF | A4 con portada, ficha de edición, índice con números de página, capítulos, anexos, pies y bibliografía |

El PDF usa fuentes WinAnsi. Las flechas (`→`) se traducen a `->` y las comillas se
mantienen; cualquier otro carácter fuera de ese repertoire (un ideograma, un emoji) detiene
la exportación con un mensaje que dice cuáles son, en vez de perderlos en silencio.

Los archivos quedan en `proyectos/<slug>/export/` y también se pueden descargar desde el
navegador (el HTML completo se descarga en un zip).

---

## 3. Los proyectos y Git

Cada proyecto es un repositorio Git independiente. El programa deja un commit en cada
etapa:

```
$ cd ~/TallerEditorial/proyectos/ia-agentica
$ git log --oneline
7a1c4f2 Exporta el libro
3b9e0d1 Aprueba capítulo 08
...
```

Para volver a una versión anterior:

```bash
git log --oneline
git diff <commit-anterior> HEAD -- cap/
git checkout <commit-anterior> -- cap/
```

El repositorio del programa (`TallerEditorial/`) no lleva los proyectos: cada proyecto
tiene el suyo, y se pueden subir a un servidor distinto si hace falta.

---

## 4. Configurar un proveedor de IA

En la web, pestaña *Proveedores*:

1. Se elige el proveedor y se escribe la clave.
2. Se guarda. La clave va a `~/TallerEditorial/config/provedores.json`, con permisos `600`.
3. Se elige el modelo y se pulsa *Probar*.

### Modelos locales

Ollama, LM Studio y vLLM exponen una API compatible con la de OpenAI. Se configuran con:

- URL base: `http://localhost:11434/v1` (Ollama), `http://localhost:1234/v1` (LM Studio);
- modelo: el identificador que muestre el servidor (`llama3.2`, `qwen2.5`, ...);
- clave: vacía o cualquier texto.

### Problemas habituales

| Síntoma | Causa probable |
| --- | --- |
| *El modelo no devolvió un JSON válido* | El modelo no siguió el formato. Prueba otro modelo o el modo demo |
| *Error de conexión* | La URL base del proveedor local no es correcta |
| *401 Unauthorized* | La clave está mal o caducada |
| *429 Too Many Requests* | Te has pasado de cuota o de ritmo. El programa reintenta solo tres veces; si persiste, espera un poco |
| *El capítulo sale cortado* | El modelo no da abasto con el tamaño: sube `max_tokens` o divide el capítulo |

---

## 5. Configurar el modo demostración

Sin tocar nada, el proveedor activo es *demo*. Para fijar un proveedor por defecto, edita
`~/TallerEditorial/config/provedores.json`:

```json
{
  "activo": "ollama",
  "proveedores": {
    "ollama": {
      "etiqueta": "Ollama (local, compatible OpenAI)",
      "base": "http://127.0.0.1:11434/v1",
      "modelo": "llama3.2",
      "clave": ""
    }
  }
}
```

---

## 6. Comprobaciones desde la terminal

```bash
# Tests
python3 -m unittest discover -s tests -v

# Texto corrupto en los manuscritos (mezclas de idiomas, alfabetos ajenos)
python3 tools/lint_texto.py seed_data/libros/ia-agentica

# Estructura del PDF: número de páginas, coherencia del índice y de los pies
python3 tools/verificar_pdf.py ruta/al/libro.pdf
```

El verificador de PDF comprueba que el índice apunta a la página correcta de cada título y
que cada página lleva su número. Es la comprobación que detecta que el índice se ha
quedado desfasado al añadir o quitar contenido.

El detector de texto corrupto (`tools/lint_texto.py`) es la misma comprobación que hace la
validación del proyecto, pero aplicada a un directorio entero. Los errores (alfabetos no
latinos, palabras pegadas de dos idiomas) bloquean la exportación; las palabras en inglés
se informan como aviso.

---

## 7. Preguntas frecuentes

**¿Puedo cambiar el tamaño de página del PDF?**
Sí: `exportar_pdf(libro, destino, tamano="6x9")` para un formato de libro de bolsillo.

**¿Se puede exportar solo un capítulo?**
No. El libro se exporta completo, que es lo que hace que tenga índice y paginación
coherentes.

**¿Se puede escribir en Markdown con una herramienta externa?**
Sí. Los archivos de `cap/`, `labs/`, `anexos/` y `glosario.md` son Markdown normal. Si los
editas fuera, el programa los lee tal cual al exportar.

**¿Qué pasa si borro un archivo de `cap/`?**
El programa lo detecta y el libro se exporta con los capítulos que queden. El índice se
rehace en cada exportación.

**¿Por qué no me deja exportar?**
Porque la revisión es obligatoria. El mensaje dice qué falla: si la validación tiene
errores, primero corrígelos (el informe de validación va capítulo a capítulo); si lo que
falta son aprobaciones, revisa y aprueba los capítulos pendientes. El libro piloto viene
aprobado de fábrica, así que ese caso no debería dar problemas.

**¿He editado un capítulo aprobado y ya no me deja exportar?**
Es lo esperado: el contenido cambió después de la aprobación, así que el capítulo vuelve a
estado *borrador*. Ábrelo, revísalo y apruébalo otra vez.

**¿Los datos salen de mi equipo?**
Solo si tú configuras un proveedor de IA en la nube y pulsas *Redactar*. Todo lo demás
—validación, edición, exportación— ocurre en local. El registro de fuentes puede
descargar páginas de Internet, pero solo las URLs que tú registras.

**¿Cómo cambio el estilo visual del HTML?**
El CSS está en `taller/exporters/styles.py`, en dos variables: `CSS_WEB` para el sitio y
`CSS_EPUB` para el libro electrónico.
