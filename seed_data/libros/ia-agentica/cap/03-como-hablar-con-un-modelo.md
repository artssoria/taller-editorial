# Cómo hablar con un modelo: patrones de prompt

## Objetivos

- Escribir una instrucción con los seis elementos que hacen útil una respuesta.
- Iterar sobre una respuesta sin empezar de cero.
- Detectar una petición ambigua antes de enviarla.
- Guardar tus mejores instrucciones como plantillas reutilizables.

## En palabras simples

Un prompt (una instrucción) no es una consulta de búsqueda. Es un **encargo de trabajo**. La diferencia es enorme: a un buscador le das palabras clave y te devuelve enlaces; a un modelo le das un encargo y te devuelve un resultado. Si el encargo está incompleto, el modelo **rellena los huecos con su suposición**, y lo hace con el mismo tono profesional con el que respondería si lo hubieras especificado.

Piensa en dos encargos. El primero: "prepárame algo para la reunión". El segundo: "prepárame un resumen de una página sobre los tres puntos del acta, con un ejemplo por punto, para clientes que no conocen el sector". En el primer caso, tu compañero tendrá que preguntar. En el segundo, ya puede trabajar. La diferencia entre un buen prompt y uno malo es, simplemente, cuánto trabajo mental le has quitado.

## Cómo funciona

El modelo responde a lo que **le pides**, no a lo que **quizas quieres**. Por eso el prompt efectivo tiene seis piezas:

| Elemento | Para qué sirve | Ejemplo |
| --- | --- | --- |
| Rol | Ajusta el tono y el vocabulario | "Eres un técnico de soporte que explica a usuarios sin formación técnica." |
| Contexto | Le da la realidad sobre la que trabajar | "Trabajamos en un taller con 6 personas; el material está en la carpeta X." |
| Tarea | Dice qué hacer, con un verbo claro | "Redacta un procedimiento de 8 pasos para cambiar la tinta." |
| Formato | Dice cómo entregar el resultado | "Tabla de 3 columnas: paso, acción, comprobación." |
| Límites | Corta las salidas infinite | "Máximo 300 palabras. No uses jerga. Si falta información, dilo." |
| Criterio de calidad | Indica cómo se evalúa la respuesta | "Cada paso debe ser ejecutable por alguien que nunca lo haya hecho." |

El último elemento es el que más se olvida y el que más mejora los resultados. Si no dices cómo se evalúa, el modelo optimiza por defecto por "suavidad" y generalidad, no por utilidad.

### Iterar: el bucle de mejora

Un prompt no se escribe de una vez. El ciclo que funciona es:

1. **Envía** la versión actual.
2. **Lee** buscando fallos concretos: información inventada, tono que no encaja, formato que no
pediste, pasos que no se pueden ejecutar.
3. **Corrige** con una instrucción de revisión, no rehazcas todo: "Mantén la estructura. Corrige
el paso 3, que no es ejecutable, y añade una comprobación después de cada paso".
4. **Repite** hasta que la respuesta sea publicable.

Este bucle es más barato que escribir un prompt "perfecto" a la primera: la mayoría de los fallos solo se ven cuando existe una respuesta delante.

## En la práctica

### El patrón completo, aplicado

> **Rol**: Eres un técnico de soporte que explica a usuarios sin formación técnica.
> **Contexto**: En un taller de reparación de impresoras tenemos 6 personas. El equipo es una HP
> LaserJet del mercado de reacondicionado y los usuarios no saben abrir el panel lateral.
> **Tarea**: Escribe el procedimiento para sustituir el cartucho de tóner y comprobar que la
> impresión sale bien.
> **Formato**: Numerado, 8 pasos como máximo. Cada paso con su comprobación en una línea aparte.
> **Límites**: Máximo 250 palabras. Sin jerga. Si un paso depende del modelo exacto, dilo y explica
> cómo identificarlo.
> **Criterio de calidad**: Que una persona sin experiencia pueda seguirlo mirando el equipo.

### Cómo dar instrucciones de corrección

| Objetivo | Instrucción que funciona |
| --- | --- |
| Acortar | "Reduce a la mitad las palabras, conserva los 5 pasos y la tabla final." |
| Cambiar el tono | "Reescribe para un teenager de 15 años, manteniendo los datos técnicos." |
| Añadir detalle | "Añade a cada paso qué comprobación visual permite darlo por bueno." |
| Corregir un error | "El paso 4 no es ejecutable con un destornillador normal. Reescríbelo." |
| Cambiar el formato | "Convierte la lista en una tabla de 4 columnas: paso, herramienta, acción, comprobación." |
| Reducir riesgo | "Marca qué pasos no debería hacer un usuario sin experiencia." |

### Señales de que tu prompt es ambiguo

- **Empieza por un sustantivo sin tarea**: "Auditoría de impresoras" → falta el verbo.
- **No dice para quién**: "resume este informe" → el tono puede ser técnico o comercial.
- **No define el formato**: "dame ideas" → obtendrás una lista arbitraria.
- **No dice qué hacer con la falta de información**: el modelo rellenará los huecos.
- **Pide "todo"**: el modelo eligirá qué es "todo".

### La tabla de referencia rápida

| Problema | Arreglo del prompt |
| --- | --- |
| Respuesta genérica | Añade el contexto concreto de tu empresa o equipo |
| Tono equivocado | Especifica rol y destinatario |
| Formato inesperado | Da el formato literal (tabla, JSON, viñetas) |
| Información inventada | Añade: "si no está en el contexto, indícalo y no lo completes" |
| Respuesta demasiado larga | Añade límites numéricos (palabras, viñetas, caracteres) |
| Tarea incompleta | Divide en dos prompts encadenados |

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| "Aquí tienes..." con contenido vacío | Petición sin tarea | Empieza por un verbo: redacta, resume, compara, lista |
| Respuesta con formato raro | Formato no especificado | Pega un ejemplo del formato que quieres |
| Se inventa datos de tu empresa | Falta contexto y no autorizas a preguntar | Añade: "si te falta información, pregúntame antes de responder" |
| Exceso de detalle técnico | Rol no adecuado | Cambia el rol a uno divulgativo |
| No sigue tus reglas | Reglas al final y en segundo plano | Pon las reglas al final pero pídele que las confirme ("¿qué reglas has aplicado?") |
| Pierdes el hilo tras varias mejoras | Contexto llenándose | Resume el estado actual del trabajo y pide continuar |

## Si algo sale mal

**Si la respuesta no sirve:** no la critiques en bloque. Escribe "el problema es X" y pide un cambio
concreto. Un modelo responde mejor a una corrección focalizada que a una reconstrucción total.

**Si la respuesta es correcta pero el tono no funciona:** no lo arregles reescribiendo todo. Pide
"misma información, dirigida a un lector con X perfil" y conserva los datos.

**Si el modelo insiste en un dato que tú sabes que está mal:** corrígelo de forma explícita. Pide que lo registre así: "ese dato no es correcto; el valor real es X. Si vuelves a citar el dato antiguo, indica de dónde lo has tomado". Si persiste, es una señal de que el dato viene del entrenamiento. En ese caso, vigila la salida completa de ese bloque.

## Casos resueltos

### Caso 1: "Redacta un correo para el cliente"

**Instrucción inicial.**

> Redacta un correo para el cliente.

**Qué devuelve el modelo.** Un correo genérico, con frases de plantilla ("queremos informarle de que
su solicitud ha sido recibida") y sin ningún dato del caso.

**Por qué.** Faltan el contexto, el motivo y el destinatario real.

**Instrucción reescrita.**

> **Rol**: Escribes el correo de respuesta de un taller de reparación de equipos.
> **Contexto**: El cliente P-1024 escribió ayer pidiendo si su impresora ya está lista. El estado
> real en `pedidos.csv` es "en reparación" y la fecha estimada es el 14 de febrero.
> **Tarea**: Redacta el correo que Rosa enviará al cliente.
> **Formato**: Cuatro frases, máximo 110 palabras. Empieza Confirmando que su pedido es el P-1024.
> **Límites**: No inventes el motivo de la reparación ni ofrezcas discounts. Si necesitas un dato que
> no está aquí, escribe el marcador de pendiente.
> **Criterio de calidad**: Que el cliente sepa qué pasa con su equipo y cuándo volverá a saber algo.

**Resultado.** Un correo con el número de pedido, el estado y la fecha. Rosa solo añade el saludo.

### Caso 2: "Extrae los datos de estas 30 facturas"

**Instrucción inicial.**

> Extrae los datos de las facturas que te paso.

**Qué devuelve el modelo.** Una lista en prosa, con las fechas en distintos formatos y dos facturas
sin datos.

**Instrucción reescrita.**

> **Rol**: Eres un asistente administrativo que prepara datos para una hoja de cálculo.
> **Contexto**: Te paso 30 facturas en texto. Cada una tiene número, fecha, concepto, base imponible
> e IVA.
> **Tarea**: Extrae esos cinco campos de cada factura.
> **Formato**: Devuelve una tabla Markdown con las columnas: numero, fecha, concepto, base, iva. Usa
> el formato de fecha AAAA-MM-DD y el número con dos decimales.
> **Límites**: Si una factura no tiene un campo, escribe "falta" en esa celda. No calcules valores que
> no estén escritos.
> **Criterio de calidad**: Que la tabla se pueda copiar a una hoja de cálculo sin retocar.

**Resultado.** Una tabla lista para pegar. Los "falta" señalan los casos que una persona debe
revisar, que es exactamente lo que se quería.

### Caso 3: "Explícame este error"

**Instrucción inicial.**

> ¿Qué es un error de tipo?

**Qué devuelve el modelo.** Una explicación abstracta con ejemplos de languages que no usas.

**Instrucción reescrita.**

> **Rol**: Explicas errores de programación a personas que están aprendiendo.
> **Contexto**: Estoy en un curso de Python y ayer apareció este mensaje: `TypeError: unsupported
> operand type(s) for +: 'int' and 'str'`.
> **Tarea**: Explica qué significa el error, por qué ocurrió en este caso concreto y cómo corregirlo.
> **Formato**: Tres apartados: qué dice el mensaje, qué lo causó, cómo se arregla. Con un ejemplo de
> código antes y después.
> **Límites**: No uses más de dos jerga terms sin explicarlos. Si hay varias causas posibles, explica
> la más frecuente y menciona la otra en una línea.
> **Criterio de calidad**: Que la persona pueda corregir el error sin preguntarte nada más.

**Resultado.** Una explicación que conecta el mensaje concreto con la causa y con la solución.

## Preguntas frecuentes del lector

**¿Cuántas versiones de un prompt debo probar?**
Tres es un buen número: la primera casi siempre falla, la segunda corrige lo evidente y la tercera suele ser la buena. Si después de cinco versiones sigue fallando, el problema no es el prompt: es la tarea.

**¿Qué hago si el modelo no entiende lo que le pido y se inventa una tarea?**
Añade al principio una frase de control: "Si lo que pido no está en el contexto, dímelo antes de responder". Y dale una salida legítima: "necesito el archivo X".

**¿Sirve pedirle que "actúe como experto"?**
Sirve poco. "Experto en IA" no aporta información útil. "Eres un técnico de soporte que explica a usuarios sin formación" sí, porque describe el tono y el nivel de detalle que quieres.

**¿Debería guardar las plantillas en un solo archivo o en archivos separados?**
Archivos separados, uno por tarea, con un nombre que explique el uso. Eso permite versionarlos, duplicarlos para variantes y que varias personas los usen sin tocarse.

## Para profundizar

- Escribe la versión más corta posible de una de tus plantillas y compárala con la versión
completa. Aprende de la diferencia.
- Toma las tres correcciones que más has hecho este mes y conviértelas en reglas fijas. Esa es la
vía más rápida para mejorar cualquier prompt.
- Continúa con el capítulo 4: una plantilla buena es el principio de un flujo; un flujo es lo que
hace que la IA ahorre tiempo de verdad.

## Checklist

- [ ] Mi instrucción tiene rol, contexto, tarea, formato, límites y criterio de calidad.
- [ ] Empiezo por un verbo claro.
- [ ] Digo para quién es el resultado.
- [ ] He definido qué hacer si falta información.
- [ ] He dado límites numéricos, no adjetivos.
- [ ] He revisado la respuesta buscando fallos concretos antes de iterar.
- [ ] He guardado las instrucciones que funcionaron como plantilla.

## Práctica

**Reescribir cinco prompts (45 minutos)**

1. Escribe cinco instrucciones reales que hayas usado esta semana (puede ser del trabajo, del estudio
o de la vida diaria).
2. Para cada una, ident qué elemento falta de los seis.
3. Reescríbela con el patrón completo.
4. Ejecuta las dos versiones (la original y la reescrita) en el mismo modelo.
5. Evalúa con una escala de 1 a 5: ¿la respuesta es más útil? ¿más fácil de leer? ¿menos datos
inventados?
6. Guarda la mejor versión en un archivo `plantillas.md` con un nombre corto que explique para qué
sirve.

**Resultado esperado:** un archivo con cinco plantillas probadas y una tabla de comparación de
resultados. Ese archivo es el punto de partida del capítulo 4.

## Mini-test

1. ¿Cuáles son los seis elementos de un prompt efectivo?
2. ¿Por qué es mejor iterar que escribir el prompt perfecto a la primera?
3. ¿Qué le falta a esta instrucción: "redacta un email para el cliente"? (dos respuestas válidas)
4. ¿Cómo se pide una corrección focalizada?
5. ¿Por qué conviene decir "si te falta información, pregúntame"?

### Soluciones

1. Rol, contexto, tarea, formato, límites y criterio de calidad.
2. Porque los fallos de una respuesta solo se ven cuando ya existe una respuesta; el ciclo de
revisar y corregir cuesta menos_tokens y es más preciso.
3. Le falta el contexto (de qué email se trata), el tono o destinatario, el formato (largo o breve,
con qué estructura) y a menudo el propósito (pedir disculpa, informar de una avería, reclamar).
4. Nombrando el problema concreto: "el paso 4 no es ejecutable con esa herramienta; reescríbelo".
5. Porque sin esa autorización el modelo rellena los huecos con suposiciones; con ella te pregunta
y te da la oportunidad de aportar el dato real.
