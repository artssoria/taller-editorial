# Proveedores de IA

Taller Editorial habla con los modelos por HTTP. La capa común está en
`taller/providers.py` y cada proveedor traduce una llamada a su formato.

---

## 1. Configuración

Las claves se guardan en `~/TallerEditorial/config/provedores.json`, con permisos `600`:

```json
{
  "activo": "ollama",
  "proveedores": {
    "openai": {
      "etiqueta": "OpenAI",
      "base": "https://api.openai.com/v1",
      "modelo": "gpt-4o-mini",
      "clave": ""
    },
    "ollama": {
      "etiqueta": "Ollama (local, compatible OpenAI)",
      "base": "http://127.0.0.1:11434/v1",
      "modelo": "llama3.2",
      "clave": ""
    }
  }
}
```

El campo `activo` decide qué proveedor usa el botón *Redactar*. Se puede cambiar desde la
web (pestaña *Proveedores*); el archivo es la forma de dejarlo fijo.

La clave también se puede tomar de una variable de entorno. Si el archivo no trae clave y
la variable está definida, se usa la variable:

| Proveedor | Variable de entorno |
| --- | --- |
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Gemini | `GEMINI_API_KEY` |
| Ollama | `OLLAMA_HOST` |
| LM Studio | `LMSTUDIO_BASE` |
| vLLM | `VLLM_BASE` |

---

## 2. Proveedores en la nube

### OpenAI

| Campo | Valor |
| --- | --- |
| Tipo | `openai` |
| URL base | `https://api.openai.com/v1` |
| Clave | La de la plataforma, empieza por `sk-` |
| Variable de entorno | `OPENAI_API_KEY` |

Pide el endpoint `chat/completions` con los mensajes en el formato estándar:

```json
{"model": "...", "messages": [{"role": "system", "content": "..."}],
 "temperature": 0.4, "max_tokens": 6000}
```

### Anthropic

| Campo | Valor |
| --- | --- |
| Tipo | `anthropic` |
| URL base | `https://api.anthropic.com/v1` |
| Clave | La de la plataforma, empieza por `sk-ant-` |
| Variable de entorno | `ANTHROPIC_API_KEY` |

Dos diferencias con OpenAI que ya están resueltas en el adaptador:

- el system prompt va en un campo aparte, no como mensaje;
- `max_tokens` es obligatorio: si no se envía, la API responde con error.

### Gemini

| Campo | Valor |
| --- | --- |
| Tipo | `gemini` |
| URL base | `https://generativelanguage.googleapis.com/v1beta` |
| Clave | La de Google AI Studio |
| Variable de entorno | `GEMINI_API_KEY` |

El contenido se manda como lista de partes:

```json
{"contents": [{"role": "user", "parts": [{"text": "..."}]}], "generationConfig": {...}}
```

---

## 3. Proveedores locales

Ollama, LM Studio, vLLM, llama.cpp y cualquier otro servidor que exponga la API de
OpenAI se configuran con el tipo `compatible`.

| Servidor | URL base | Modelo de ejemplo |
| --- | --- | --- |
| Ollama | `http://localhost:11434/v1` | `llama3.2`, `qwen2.5`, `mistral` |
| LM Studio | `http://localhost:1234/v1` | el identificador que muestre el servidor |
| vLLM | `http://localhost:8000/v1` | el nombre con el que se arrancó |

La clave se puede dejar vacía: esos servidores no suelen comprobar nada. Si el servidor
la exige, se pone cualquier texto.

### Requisitos de memoria

| Tamaño del modelo | RAM recomendada | Uso razonable |
| --- | --- | --- |
| 3B | 8 GB | Prueba, tareas simples |
| 7B-8B | 16 GB | Uso diario |
| 13B | 24 GB | Calidad alta |
| 30B+ | 32 GB+ | Solo si el equipo lo tiene |

Un modelo local no escribe con la misma calidad que uno de nube. Para la redacción de
capítulos, la diferencia se nota; para extraer datos de una tabla, suele ser suficiente.

---

## 4. El modo demostración

Es el proveedor por defecto y no hace ninguna llamada de red. Devuelve:

- un temario con la estructura correcta y marcadores `[PENDIENTE]`;
- un capítulo con los apartados pedagógicos y marcadores `[PENDIENTE]`.

Sirve para probar el flujo completo del programa sin gastar tokens ni enviar nada. Los
marcadores hacen que la validación falle, que es lo correcto: el capítulo no está
terminado. Lo que sí está terminado es la estructura: el esqueleto del demo lleva todos
los apartados pedagógicos que pide la plantilla (Objetivos, En palabras simples, Cómo
funciona, En la práctica, Errores frecuentes, Si algo sale mal, Checklist, Práctica,
Mini-test y Soluciones), de modo que el único error que reporta el validador es el texto
que falta.

---

## 5. Parámetros que importan

| Parámetro | Dónde se cambia | Para qué sirve |
| --- | --- | --- |
| `temperature` | En el código (`taller/providers.py`) y en la llamada al proveedor | Más baja = más repetible. Para plantillas y tareas de datos, 0.2 |
| `max_tokens` | En el código; el pipeline usa 6000 para capítulos | Si el capítulo sale cortado, súbelo; si el modelo se demora, bájalo |
| `json_mode` | Lo activa el pipeline al pedir el temario | El temario se pide en JSON. El adaptador de Gemini lo ignora: el prompt ya pide JSON |

Si el modelo no devuelve un JSON válido para el temario, el error es:

```
El modelo no devolvió un JSON válido
```

La causa habitual es un modelo pequeño que no sigue el formato. Se arregla con un modelo
mayor o con un prompt más explícito (`taller/pedagogy/prompts.py`).

---

## 6. Errores frecuentes

| Mensaje | Qué significa | Qué hacer |
| --- | --- | --- |
| `Error de conexión` | El servidor no responde | Comprueba la URL base y que el servidor está arrancado |
| `401 Unauthorized` | La clave no vale | Revísala en el panel del proveedor |
| `429 Too Many Requests` | Te has pasado de cuota o de ritmo | El programa reintenta tres veces con espera creciente; si persiste, espera un poco |
| `El modelo no devolvió un JSON válido` | La respuesta no es JSON | Prueba otro modelo |
| `Respuesta vacía` | El modelo devolvió una respuesta sin contenido | Sube `max_tokens` |
| `El capítulo sale cortado a la mitad` | Se agotaron los tokens | Sube `max_tokens` a 8000 o divide el capítulo en dos |

Los errores transitorios (red caída, `429`, `500`, `502`, `503`, `504`) se reintentan
solos tres veces, esperando 2 y 4 segundos. Los definitivos (clave incorrecta, petición
mal formada) se avisan enseguida, porque reintentar no los arregla.

---

## 7. Cómo saber qué modelo se usó

Cada capítulo guarda en su cabecera (`cap/<id>-<slug>.md`) el proveedor, el modelo y el
estado de la revisión. Es lo que permite responder a la pregunta "¿este párrafo lo
escribió el modelo grande o el pequeño?" y detectar cambios de calidad después de
actualizar un proveedor.

---

## 8. Añadir un proveedor nuevo

Hacen falta tres cosas:

1. Una clase que herede de `Provider` y implemente `chat()`.
2. Una entrada en `PROVEEDORES_CONOCIDOS` (`taller/providers.py`) con `etiqueta`, `base`,
   `modelo`, `variable_entorno` y `clase`.
3. Si el proveedor tiene su propio formato, un adaptador que traduzca la llamada.

La interfaz es deliberadamente pequeña: `chat(system, user, modelo=None, temperature=0.4,
max_tokens=3000, json_mode=False)` devuelve un `Respuesta` con `texto`, `modelo`,
`proveedor` y `uso`. Todo lo que el pipeline necesita saber de una llamada cabe ahí.
