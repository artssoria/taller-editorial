# Cómo funciona un modelo de lenguaje sin matemáticas

## Objetivos

- Explicar qué es un token y por qué importa al escribir instrucciones.
- Describir qué es la ventana de contexto y cómo se agota.
- Explicar por qué un modelo puede inventar datos con total seguridad.
- Calcular aproximadamente cuántas "palabras" cabe en una conversación.

## En palabras simples

Un modelo de lenguaje **no lee letras**. Convierte tu texto en **tokens**, que son trozos de palabra: "impresora" puede ser un token o dos; "impresoras" puede ser uno. Cada token se convierte en un número, y el modelo calcula qué token tiene más probabilidades de venir después, una y otra vez.

La analogía útil es la de un **escribiente con una memoria muy grande y una atención imperfecta**. Recuerda muchísimo, pero recuerda "en bloque": cuando te pide el cuarto párrafo del informe, puede recordar el tono general del informe y no el detalle exacto. Por eso un modelo "olvida" el principio de una conversación larga, o confunde dos números parecidos.

De ahí salen tres conceptos que te van a servir el resto del libro:

- **Token**: la unidad con la que el modelo mide el texto. Es la "moneda" del modelo.
- **Ventana de contexto**: cuánta información puede tener presente a la vez. Es la mesa de trabajo.
- **Alucinación**: cuando el modelo completa con una respuesta plausible pero no verificada.

## Cómo funciona

El proceso, siempre igual, tiene cuatro pasos:

1. **Trocear.** Tu texto se convierte en tokens.
2. **Mirar el contexto.** El modelo calcula, para cada posición, a qué tokens anteriores debe
prestar atención (esto se llama *atención*).
3. **Predecir.** En cada posición elige el token siguiente más probable, con algo de azar
(la "temperatura" que luego verás en la configuración).
4. **Repetir.** Lo añade al texto y vuelve al paso 2 hasta terminar la respuesta.

De aquí se derivan las tres prácticas que te ahorrarán sorpresas:

**El contexto es un presupuesto, no una memoria.** Cuando se llena, el modelo descarta lo más
antiguo. Si le pides que "resuma todo lo que hemos hablado", puede que no vea el principio.

**La longitud de la entrada y de la salida comparten presupuesto.** En una interfaz con modelos
modernos suele existir un límite de tokens de entrada y otro de salida; algunos servicios de contexto largo cobran más o tardan más.

**La aleatoriedad es una herramienta.** Temperatura 0 produce respuestas más deterministas (útil
para tareas repetibles); temperatura alta produce más variación (útil para idear). No es que el modelo "invente" en un caso y "no" en otro: es que explores opciones distintas.

Sobre el último punto conviene un matiz técnico: el modelo no "sabe" lo que es una fuente. No tiene un mecanismo que le permita decir "no lo sé" por principles de exactitud; el comportamiento de rechazar preguntas suele aparecer por el entrenamiento y por el diseño de la interfaz. Por eso el control de calidad no puede apoyarse en la confianza del modelo, sino en **tu** verificación.

## En la práctica

Antes de una tarea con documentos, mide el presupuesto. Es más rápido que dos reintentos:

1. **Cuenta palabras del material.** Como aproximación, una palabra aproximadamente 1,3 tokens en español; un
texto de 1.000 palabras suele pesar entre 1.200 y 1.500 tokens.
2. **Suma tu instrucción.** Las instrucciones largas consumen el mismo presupuesto.
3. **Deja sitio para la respuesta.** Si el límite total es de 8.000 tokens y tu entrada ocupa 6.000,
solo tendrás 2.000 para la respuesta: quizá se corte a media frase.
4. **Trocea si es necesario.** En lugar de pegar 40 páginas, pega la sección relevante y di
explícitamente: "Usa únicamente el fragmento siguiente; si la respuesta necesita información que no está aquí, dilo".

Ejemplo de petición con control de contexto:

> Contexto: [fragmento de 800 palabras].
> Tarea: extrae los tres problemas técnicos que menciona el informe y, para cada uno, la
> recomendación asociada.
> Si algún problema no tiene recomendación en el fragmento, escribe "sin recomendación en el
> fragmento". No completes con suposiciones.

Esta formulación hace tres cosas: acota el material, define el formato y **da una salida legítima para la falta de información** (algo que reduce muchísimo las invenciones).

### Cómo se nota el límite de contexto en la práctica

| Síntoma | Causa | Solución |
| --- | --- | --- |
| "Antes dijiste otra cosa" | Se perdió el inicio de la conversación | Resume lo esencial y pégalo de nuevo |
| Respuesta cortada a media frase | Se agotó el presupuesto de salida | Pide un formato más corto o divide la tarea |
| "No aparece en el documento" | El documento no cabía completo | Trocea y procesa parte por parte |
| Respuesta distinta cada vez | Aleatoriedad alta | Baja la temperatura o fija una plantilla |

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| El modelo inventa una cita | Completa el formato de cita sin consultar nada | Pide enlaces y verifica uno por uno |
| "Entiende" solo la mitad del PDF | El archivo no se procesó completo o se truncó | Comprueba que el texto se pegó, no solo el enlace |
| El resultado cambia mucho entre intentos | Temperatura alta | Baja la temperatura o guarda una plantilla validada |
| Repite el texto de la instrucción | Contexto casi lleno y poca señal | Reduce el material y sé explícito con la tarea |
| Aplica el formato del documento pegado | El formato es ambiguo en la instrucción | Especifica la salida: "devuelve una tabla de 3 columnas" |

## Si algo sale mal

**Si el modelo dice que no encuentra algo que sí está en el documento:** comprueba primero que el documento se pegó como texto y no como enlace. Luego reduce el documento a la sección relevante. Repite la pregunta citando el fragmento concreto: "¿el fragmento menciona X? responde sí o no y cita la frase".
documento se pegó como texto y no como enlace; luego reduce el documento a la sección relevante y repite la pregunta citando el fragmento concreto ("¿el fragmento menciona X? responde sí/no y cita la frase").

**Si inventa datos con seguridad total:** no insistas preguntando "¿estás seguro?". Pregunta mejor:
"¿qué fuentes has usado para ese dato y dónde puedo comprobarlos?". Si no puede responder, ya tienes la confirmación de que era una invención.

**Si el resultado es demasiado largo:** no lo pidas "más corto" sin más. Indica el formato exacto:
"máximo 5 viñetas de 12 palabras cada una" o "una tabla de 3 filas y 2 columnas". Los límites concretos funcionan mejor que los adjetivos.

## Casos resueltos

### Caso 1: "El resumen sale cortado"

**Situación.** Pides un resumen de un informe de 3.000 palabras. El modelo responde con seis viñetas
y la última termina a media frase.

**Diagnóstico.** No es un fallo del modelo: es el presupuesto. La entrada ocupan la mayor parte de
la ventana de contexto y solo queda sitio para una salida corta.

**Solución aplicada.**

1. Se pide primero un mapa: "lista los 12 apartados del informe con una línea cada uno".
2. Se eligen los apartados que interesan y se vuelve a pedir el detalle solo de esos.
3. Se fija el formato: "máximo 5 viñetas, 20 palabras cada una".

**Regla que queda:** si la respuesta se corta, divide la entrada. Si divides la entrada, no
necesitas un modelo más grande: necesitas dos preguntas mejor hechas.

### Caso 2: "El modelo cita una norma que no existe"

**Situación.** Un informe habla de "la normativa de ciberseguridad de 2026" y la referencia tiene un
aspecto impecable, con número de documento y fecha.

**Diagnóstico.** El modelo ha generado un formato de cita plausible. La referencia no existe en el
registro de fuentes del proyecto, así que el validador la marca como huérfana y el capítulo no se puede aprobar.

**Solución aplicada.**

1. Se elimina la cita del texto.
2. Se sustituye por el contenido que sí tiene una fuente, o por el marcador de pendiente.
3. Se registra la referencia real en el registro de fuentes, con su URL y su fecha de consulta.

**Regla que queda:** una cita sin fuente registrada no es una cita: es una suposición con formato.

### Caso 3: "Dos personas del equipo obtienen respuestas distintas"

**Situación.** Tú y un compañero escribís lo mismo y recibís respuestas muy diferentes.

**Diagnóstico.** Hay dos causas posibles y conviene distinguirlas: la aleatoriedad del modelo o
instrucciones distintas. En la mayoría de casos, lo segundo: cada uno tiene su propia plantilla en su equipo y nadie las ha comparado.

**Solución aplicada.**

1. Se comparten las plantillas en un repositorio común.
2. Se fija el modelo y la versión en la configuración del equipo.
3. Se baja la temperatura en las tareas que deben salir iguales.
4. Se añade al final de cada plantilla: "si el resultado no cumple estas condiciones, pregunta antes
de responder".

**Regla que queda:** si la respuesta tiene que ser repetible, el prompt tiene que estar guardado y
versionado, no memorizado.

## Preguntas frecuentes del lector

**¿Cuántas palabras debería tener mi instrucción?**
Ni muy corta ni muy larga. Una instrucción de una frase es ambigua. Una de tres páginas esconde la tarea real. El punto dulce está entre 80 y 250 palabras, con un bloque por cada elemento del patrón.

**¿El modelo entiende mejor en inglés?**
En general sí: la mayor parte de los datos de entrenamiento están en inglés, y los términos técnicos suelen estar en inglés de todas formas. Escribe la instrucción en el idioma que domines, pero no traduzcas los nombres de funciones, parámetros o comandos.

**¿Por qué el modelo repite la última frase de mi instrucción?**
Suele ser un signo de que la tarea no está clara: el modelo se queda con lo último que ha leído. Añade al final una frase que diga qué quieres exactamente, y no qué has contado.

**¿Se puede "resetear" un modelo en mitad de una conversación?**
No hay un botón de reinicio, pero puedes empezar una conversación nueva y pegar un resumen del estado. Es exactamente lo que hace el "arrastre de contexto" del que hablamos en el capítulo 4: un resumen con los datos, no la conversación entera.

## Para profundizar

- Haz el ejercicio de contar tokens con tres documentos de tamaños distintos y comprueba cómo
cambia tu estimación. Te dará una regla propia, que es más útil que la regla general.
- Anota el presupuesto de contexto del modelo que uses (suele estar en la documentación del
proveedor) y anótalo en la primera página de tu cuaderno de trabajo.
- Lee el capítulo 9 antes de usar cualquier dato producido por IA en un documento firmado.

## Checklist

- [ ] Sé qué es un token y por qué las palabras no coinciden con tokens.
- [ ] Estimo el tamaño del contexto antes de pegar un documento largo.
- [ ] Dejo espacio para la respuesta en el presupuesto.
- [ ] Troceo el material en lugar de esperar que el modelo "lo lea todo".
- [ ] Doy una salida legítima para el caso de "no hay información suficiente".
- [ ] No confío en una cita solo porque el modelo la formatea bien.

## Práctica

**Medir el contexto de un documento real (30 minutos)**

1. Elige un documento de trabajo de entre 500 y 2.000 palabras.
2. Copia su texto en un editor y cuenta las palabras con la herramienta que uses.
3. Calcula los tokens estimados (palabras × 1,3) y anótalo.
4. Pega el documento en un chat de IA y pide un resumen de 5 viñetas, sin más instrucciones.
5. Repite con esta instrucción: "Usa solo el fragmento anterior. Cita la frase que respalda cada
viñeta. Si no hay respaldo, escribe 'noFound en el fragmento'".
6. Compara: ¿qué versión te sirve más? ¿qué errores corrige la segunda?

**Resultado esperado:** una tabla con dos columnas (versión, errores detectados) y una conclusión
escrita en una frase: "la versión con control de contexto y formato estricto me sirve porque...".

## Mini-test

1. ¿Qué es un token y por qué no coincide con una palabra?
2. ¿Qué ocurre cuando la ventana de contexto se llena?
3. ¿Por qué el modelo no puede decir "no lo sé" de forma fiable?
4. ¿Qué significa "temperatura 0" en la práctica?
5. ¿Por qué pedir "máximo 5 viñetas de 12 palabras" funciona mejor que "hazlo corto"?

### Soluciones

1. Es la unidad mínima con la que el modelo procesa el texto; una palabra puede dividirse en varios
tokens y un token puede contener partes de varias palabras.
2. Se descarta lo más antiguo, por lo que el modelo "olvida" el principio de la conversación o del
documento, y la salida puede quedar corta si no queda presupuesto.
3. Porque su salida se genera TOKEN a token por probabilidad; el comportamiento de negativa depende
del entrenamiento y de la interfaz, no de una comprobación de veracidad.
4. Que la generación es más determinista: para la misma entrada tiende a producir salidas muy
parecidas. Útil en tareas repetibles.
5. Porque un límite concreto (cantidad y longitud) se puede cumplir; un adjetivo como "corto" es
ambiguo y cada modelo lo interpreta de otra manera.
