# Verificación, fuentes y trazabilidad

## Objetivos

- Aplicar un protocolo de verificación en tres pasos antes de publicar una salida de IA.
- Registrar fuentes con fecha de consulta y dato verificable.
- Usar la procedencia del contenido para proteger el trabajo que entregas.
- Escribir el "anexo de método" de un documento elaborado con IA.

## En palabras simples

Un modelo de lenguaje escribe con el mismo aplomo un dato verificado y uno inventado. La diferencia entre un texto fiable y uno peligroso no está en el estilo: está en **la disciplina de comprobar**.

Piensa en la diferencia entre un directorio que te da la dirección de una empresa y un ninfa que te da una dirección plausible. Ambas tienen el mismo formato. Solo una tiene un procedimiento de verificación detrás.

La regla más útil que puedes aprender en este libro es corta: **todo dato verificable que llegue a un documento final tiene que pasar por una fuente que puedas abrir**. Si la fuente no existe, el dato no va al documento. Punto.

## Cómo funciona

El protocolo de tres pasos que usamos en este libro, y que funciona en cualquier sector:

### Paso 1 — Clasificar

Separa las afirmaciones de la salida en dos grupos:

| Tipo | Ejemplo | Tratamiento |
| --- | --- | --- |
| **Verificable** | "La agencia regulatoria publicó una norma el 12 de marzo de 2026" | Comprobar en fuente primaria |
| **Interpretación** | "Esa norma obliga a los talleres pequeños a X" | Comprobar el razonamiento y la fuente que lo sostiene |
| **Estilo o forma** | "Conviene empezar el informe con un resumen" | No se comprueba; se juzga |

Todo el esfuerzo de verificación se concentra en los dos primeros grupos. El tercero no genera riesgo de falsedad.

### Paso 2 — Buscar la fuente primaria

Orden de preferencia:

1. **Fuente primaria**: la norma, el manual oficial, el registro público, el contrato, el dato
original. Es la única que sirve para afirmar.
2. **Fuente oficial secundaria**: guías de organismos públicos, documentación del fabricante.
3. **Artículo de prensa o blog**: sirve para orientarse, no para citar como verdad.
4. **Respuesta del propio modelo**: no es una fuente. Si el modelo dice "según la norma X", hay que
abrir la norma X.

Una fuente secundaria que resume puede contener errores de interpretación; por eso el libro exige guardar la fuente primaria y su fecha de consulta. Las guías técnicas que usamos en este material son un ejemplo. Cada afirmación sobre seguridad o sobre protocolos lleva el código de su fuente [S-004] [S-005] [S-007]. Así puedes abrirla y comprobarla.

### Paso 3 — Registrar

Por cada dato verificable que sobreviva a la verificación, guarda:

| Campo | Ejemplo |
| --- | --- |
| Dato | "La autorización es opcional en MCP" |
| Fuente | S-005 (especificación de MCP) |
| URL | la del registro de fuentes |
| Fecha de consulta | 2026-02-11 |
| Qué respalda | la sección concreta del documento |

El registro de fuentes del proyecto cumple esta función. Cuando un cliente o un inspector pregunta "¿de dónde sale esto?", la respuesta es una línea, no una investigación.

### La procedencia del contenido (C2PA)

Además de citar, hay una segunda capa: **la procedencia técnica del archivo**. La Coalition for Content Provenance and Authenticity ha desarrollado el estándar C2PA. Los "credenciales de contenido" son metadatos verificables. Registran quién produjo el archivo, con qué herramientas y qué ediciones se hicieron [S-009] [S-010].

Conviene entender bien qué son y qué no son:

- **Sí son**: una etiqueta verificable con el historial del archivo; si alguien manipula el
contenido, el sistema lo detecta.
- **No son**: un certificado de que el contenido es "verdadero". La propia iniciativa lo explica:
los credenciales de contenido son como una etiqueta nutricional, no un sello de calidad [S-009].

Para tu trabajo, esto significa dos cosas prácticas:

1. Puedes **conservar los credenciales** al entregar un archivo para que el cliente vea el
recorrido de la edición.
2. Puedes **revisar los credenciales** de los archivos que recibes, para saber con qué se fabricaron.

## En la práctica

### El protocolo aplicado a un informe generado con IA

1. **Pide el informe con fuentes.** "Incluye junto a cada dato verificable el identificador de la
fuente del registro, con su URL". Si el modelo responde con una fuente que no está en el registro, se descarta: no existe.
2. **Extrae las afirmaciones verificables.** Haz una lista numerada. En un informe de 1.500
palabras suelen aparecer entre 8 y 20.
3. **Abre cada fuente y localiza la frase** que respalda la afirmación. Si no la encuentras, la
afirmación no está respaldada: o la localizas en otra fuente o la marcas como pendiente.
4. **Corrige el texto** sustituyendo o eliminando lo que no se sostiene.
5. **Registra** la fecha de consulta y el fragmento que respalda cada dato.
6. **Añade el anexo de método** al documento: qué herramientas se usaron, qué se verificó
manualmente, qué queda sin verificar y con qué fecha.

### El anexo de método (modelo listo para usar)

> **Anexo: método de elaboración**
> Este documento se preparó con ayuda de herramientas de IA generativa (modelo y versión:
> [modelo, versión], fecha de uso: [fecha]).
> Las afirmaciones verificables se comprobaron contra las fuentes listadas en el apartado de
> referencias, consultadas el [fecha de consulta].
> La revisión editorial y la aprobación final fueron realizadas por [nombre, rol].
> Quedan sin verificar: [lista de puntos pendientes, o "ninguno"].

Este anexo protege a quien lo suscribe, informa a quien lo lee y es, además, una práctica de calidad que ya se está extendiendo en organizaciones que usan IA.

### La regla de los tres filtros antes de enviar

| Filtro | Pregunta | Si falla |
| --- | --- | --- |
| Exactitud | ¿He abierto la fuente de cada dato? | Corregir o eliminar |
| Vigencia | ¿La fuente es actual y no está obsoleta? | Actualizar o marcar la fecha |
| Adecuación | ¿El texto es apto para el destinatario y la ley? | Ajustar antes de enviar |

Un cuarto filtro que muchos olvidan: **¿he declarado el uso de IA donde corresponde?** No es obligatorio en todas partes, pero sí es una práctica de honestidad profesional que evita malentendidos cuando el cliente o el público lo detecta.

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| El modelo da enlaces que no existen | Completa el formato de cita | Comprobar cada URL; si no abre, la afirmación no entra |
| "Lo dice en la documentación" | Se acepta la referencia del modelo | Abrir la documentación y localizar la frase |
| Dato viejo en el documento | Fuente no actualizada | Revisar la fecha de publicación y buscar versión actualizada |
| Se citan blogs y prensa | fuentes de segundo nivel | Buscar la fuente primaria y citarla |
| Nadie sabe quién revisó | Falta el anexo de método | Añadir el anexo con responsable y fecha |
| Credenciales de contenido "verifican" la verdad | Confusión entre procedencia y veracidad | Explicar la diferencia al cliente [S-009] |

## Si algo sale mal

**Si después de publicar descubres un dato falso:** corrige la fuente, actualiza el documento, y
registra la incidencia. En un informe interno, la corrección es parte del proceso; en material publicado, además, hay que avisar a quien lo distribuirá.

**Si el cliente pide "las fuentes" y no las tienes registradas:** ese es el momento de volver al
registro y reconstruirlo. Si no puedes, aplica desde ahora el protocolo de registro para que no vuelva a pasar.

**Si el modelo insiste en una afirmación que tú has comprobado que es falsa:** añade al prompt una
regla explícita: "no menciones [X]; se ha verificado que es incorrecto". Y comprueba si vuelve a aparecer: si aparece, trátalo como un dato contaminado y revisa las otras afirmaciones del mismo bloque.

## Casos resueltos

### Caso 1: Un informe con cinco errores

**Situación.** Un informe de 900 palabras generado con IA contiene un apartado de normativa, tres
cifras y una cita a un documento que nadie encuentra.

**Proceso aplicado.**

1. Se extraen las afirmaciones verificables: 14 en total.
2. Se revisan una por una contra el registro de fuentes:
   - 9 respaldadas;
   - 3 parciales (la fuente existe, pero no dice exactamente eso);
   - 2 no respaldadas (cifras y una cita inventada).
3. Las 3 parciales se reescriben con el formulado que sí aparece en la fuente.
4. Las 2 no respaldadas se eliminan y se sustituyen por una frase que remite al documento oficial
sin citar datos concretos.
5. Se añade el anexo de método.

**Resultado.** Un informe que se puede defender. El coste: 50 minutos de verificación para 900
palabras. Ese dato se anota, porque es el argumento definitivo a favor de un proceso con revisión humana.

### Caso 2: Credenciales de contenido en una entrega

**Situación.** Un cliente pide las fotos retocadas de una campaña y quiere saber si se usaron
herramientas de IA.

**Respuesta.**

1. Se conserva el archivo exportado con sus credenciales de contenido, que registran el origen y el
historial de las ediciones mediante firmas que se pueden verificar [S-009] [S-010].
2. Se redacta una nota breve: qué se hizo con IA y qué se hizo de forma manual.
3. Se explica con precisión qué significan esos metadatos: son una etiqueta verificable de
recorrido, no un certificado de que la foto es "verdadera" o "auténtica" [S-009].

**Lo que se aprendió.** Explicar bien la diferencia entre procedencia y veracidad evita
interpretaciones equivocadas en la conversación con el cliente. Enseñar la etiqueta sin explicar qué dice puede generar desconfianza innecesaria.

### Caso 3: Una fuente que cambió

**Situación.** El manual de un proveedor cambia de URL y el enlace del informe deja de funcionar.

**Proceso aplicado.**

1. Se busca la URL nueva y se comprueba que el contenido es el mismo documento actualizado.
2. Se actualiza el registro de fuentes con la nueva URL y la fecha de consulta.
3. Se anota en el registro qué afirmaciones del informe se apoyaban en ese documento.
4. Se revisa si el contenido cambió en lo relevante: en este caso, solo cambiaba la navegación del
sitio.

**Lo que se aprendió.** El registro de fuentes es un activo vivo. Una fuente que caduca no es un
problema del informe: es una señal de que hay que revisarlo cada cierto tiempo, como cualquier otro documento de trabajo.

## Preguntas frecuentes del lector

**¿Cuántas fuentes necesito?**
Tantas como afirmaciones verificables distintas. En la práctica, un informe de 1.000 palabras bien documentado se apoya en 6 a 15 fuentes. Si un texto necesita 40 fuentes, quizá el texto necesita menos afirmaciones.

**¿Qué hago si la fuente es de pago?**
Se cita como fuente secundaria y se busca una alternativa pública. Si no la hay, se marca el dato como "verificado en fuente de pago, referencia interna" y se deja constancia de la fecha. Lo que no se hace es inventar la cita.

**¿Hay que verificar también las afirmaciones de opinion?**
No se verifican, pero sí se revisan. Una opinión debe estar claramente marcada como tal y no presentarse como un hecho comprobable.

**¿Qué es lo más difícil de este trabajo?**
Resistir la tentación de dar por bueno un texto porque "se ve profesional". La verificación es aburrida y es exactamente lo que sostiene la confianza en el trabajo.

## Para seguir

- Abre el último informe que publicaste y comprueba cuántas afirmaciones verificables tiene y
cuántas puedes respaldar ahora mismo.
- Crea el archivo `fuentes.json` de tu proyecto con las diez fuentes que más usas. Es el primer
paso para no volver a perder tiempo buscándolas.
- Lee el capítulo 10: todo esto se ordena en un plan de 30 días con responsables y métricas.

## Checklist

- [ ] He clasificado las afirmaciones en verificables, interpretaciones y estilo.
- [ ] He abierto la fuente primaria de cada dato verificable.
- [ ] He registrado fuente, URL, fecha de consulta y qué respalda.
- [ ] He revisado la vigencia de cada fuente.
- [ ] He añadido el anexo de método al documento.
- [ ] Sé qué son y qué no son los credenciales de contenido [S-009].
- [ ] He declarado el uso de IA donde corresponde.

## Práctica

**Verificar y corregir un informe generado con IA (60 minutos)**

1. Genera un informe breve (600-1.000 palabras) sobre un tema de tu trabajo, pidiendo fuentes.
2. Extrae la lista de afirmaciones verificables (mínimo 8).
3. Para cada una, busca la fuente primaria y comprueba si la sostiene.
4. Clasifica: respaldada / no respaldada / parcial.
5. Corrige el informe: sustituye lo que no se sostiene y márcalo como pendiente si hace falta.
6. Escribe el anexo de método con las herramientas usadas, las verificaciones hechas y lo que
queda abierto.
7. Anota cuánto tiempo has tardado: ese es el coste real de verificar, y es el dato que justifica
no automatizar la publicación sin revisión.

**Resultado esperado:** el informe corregido, la lista de verificación y el anexo de método. Este
material es un ejemplo de entregable defendible frente a un cliente.

## Mini-test

1. ¿Cuál es la diferencia entre una afirmación verificable y una interpretación?
2. ¿Por qué una fuente secundaria no basta para citar un dato normativo?
3. ¿Qué cuatro campos guarda el registro de fuentes?
4. ¿Qué son los credenciales de contenido y qué NO son?
5. ¿Por qué el anexo de método protege a quien suscribe el documento?

### Soluciones

1. La verificable se puede comprobar en una fuente concreta; la interpretación es un razonamiento
sobre datos que debe evaluarse por su solidez, no por una cita directa.
2. Porque puede contener errores de interpretación o estar desactualizada; la fuente primaria es la
que hace la norma o el dato.
3. Identificador, URL, fecha de consulta y qué afirmación concreta respalda.
4. Metadatos verificables sobre el origen y el historial de un archivo, protegidos con firmas
criptográficas [S-010]; no son un certificado de veracidad del contenido [S-009].
5. Porque deja constancia de qué se hizo con ayuda de herramientas y de qué se verificó
manualmente, lo que permite al lector juzgar la fiabilidad y al firmante demostrar su proceso.
