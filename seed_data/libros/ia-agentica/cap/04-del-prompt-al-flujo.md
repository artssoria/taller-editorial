# Del prompt al flujo de trabajo

## Objetivos

- Convertir una tarea repetitiva en un flujo de trabajo de cinco pasos.
- Crear plantillas de instrucciones reutilizables y versionadas.
- Definir puntos de control humano y qué se registra en cada paso.
- Medir el ahorro real de tiempo de un flujo con IA.

## En palabras simples

Un prompt es una **pregunta**. Un flujo de trabajo es una **puesta en escena**: quién hace qué, en qué orden, con qué material de entrada, con qué control y con qué registro.

Piensa en dos maneras de pedir ayuda. La primera: "ayúdame con los correos de los clientes". La segunda: un procedimiento. "Cada mañana a las 8:00 se toman los correos de la carpeta Reclamaciones. Se agrupan por motivo. Se redacta un borrador de respuesta por motivo con los datos del pedido. Cada borrador se envía a una persona para revisión antes de salir".

Lo segundo se puede repetir, medir y auditar. Lo primero solo funciona mientras haya una persona atenta delante. Cuando la IA se usa bien, **el valor está en el procedimiento**, no en la respuesta puntual.

## Cómo funciona

Un flujo de trabajo con IA tiene cinco piezas que conviene poder nombrar:

| Pieza | Qué es | Ejemplo |
| --- | --- | --- |
| Entrada | De dónde sale la información | Correos de la carpeta Reclamaciones |
| Preparación | Cómo se limpia y ordena | Unir hilos, quitar firmas, detectar el número de pedido |
| Instrucción | El prompt maestro, guardado y versionado | "Redacta respuesta de reclamación, tono sereno, máximo 120 palabras…" |
| Control | Quién o qué revisa antes de actuar | Una persona aprueba; nunca se envía solo |
| Registro | Qué queda guardado | Prompt usado, entrada, salida, revisor, fecha |

Los puntos de control son la parte que se olvida y la que más problemas evita. Un control puede ser:

- **Humano**: la persona aprueba, corrige o veta.
- **Automático**: una regla se comprueba (por ejemplo, que el borrador mencione el número de pedido
y el plazo de respuesta).
- **Mixto**: una regla automática filtra y una persona aprueba lo que pasa el filtro.

Los dos principios de seguridad que se aplican aquí vienen del marco general de seguridad de organizaciones: identificar qué activo se protege y qué riesgo se acepta [S-001]. En un flujo con IA, "identificar" significa enumerar qué datos entran y "proteger" significa decidir quién puede ver la salida y con qué permisos.

### Cuándo un flujo NO debe usar IA

Hay tareas donde la IA solo añade riesgo:

1. La decisión final sobre una persona (contratación, crédito, sanción): siempre con una persona.
2. El envío automático sin revisión cuando hay datos personales o reclamaciones.
3. Cualquier tarea cuyo error no se pueda corregir (transferencias, borrados masivos).
4. El resumen de datos que deben ser exactos al 100 % (facturación, fiscales, contratos): la IA
puede servir de borrador, no de fuente.

## En la práctica

### Diseñar un flujo en cinco pasos

**Paso 1 — Define el resultado y el destinatario.**
"Que cada cliente reciba una respuesta a su reclamación en 24 horas, con el número de pedido, el plazo y el estado real del pedido."

**Paso 2 — Describe la entrada.**
"Correos de la carpeta Reclamaciones. Entran con el número de pedido en el asunto o en el cuerpo."

**Paso 3 — Escribe la instrucción maestra.**

> **Rol**: Escribes respuestas de atención al cliente para un taller de reparación de equipos.
> **Contexto**: Cada correo corresponde a un pedido con número P-XXXX. El estado del pedido está en
> la columna `estado` del archivo `pedidos.csv` que se te entrega.
> **Tarea**: Redacta una respuesta que confirme la recepción, indique el estado real del pedido y
> la fecha estimada.
> **Formato**: 3 párrafos cortos, menos de 130 palabras. Primer párrafo con el número de pedido.
> **Límites**: Si el pedido no aparece en `pedidos.csv`, escribe "No he localizado su pedido" y no
> inventes fechas ni estados. No ofrezcas compensaciones ni descuentos.
> **Criterio de calidad**: Que el cliente sepa qué va a pasar y cuándo, sin tener que llamar.

**Paso 4 — Define el control y el registro.**

| Punto de control | Regla | Quién |
| --- | --- | --- |
| Entrada válida | Si no hay número de pedido legible, no se redacta | Automático |
| Coherencia | El estado usado existe en el CSV | Automático |
| Aprobación | Una persona lee y aprueba antes de enviar | Humano |
| Envío | Solo tras aprobación | Automático |

**Paso 5 — Mide.**
Registra por lote: tiempo total, tiempo de revisión, número de correcciones, incidencias.

### El archivo de plantillas

Guarda tus instrucciones en un solo archivo, con un nombre por plantilla:

```
plantillas/ 01-reclamacion-cliente.md      # rol, contexto, tarea, formato, límites, criterios 02-resumen-acta.md 03-explicacion-error.md ...
```

Cada plantilla lleva además su **fecha de revisión** y la **fuente de datos que necesita**. Una plantilla sin contexto de entrada es un texto bonito, no un flujo.

### El bucle de mejora del flujo

Después de dos semanas, revisa:

1. ¿Dónde se concentrar los errores? (Normalmente: el formato de salida y los datos que no llegan.)
2. ¿Qué correcciones se repiten? Convierte cada corrección repetida en una regla del prompt.
3. ¿Qué pasos se pueden automatizar con una comprobación? Convierte correcciones en controles.
4. ¿Qué parte del trabajo sigue siendo humana y que es mejor que se quede ahí? Suelen ser las decisiones
con margen deumedida.

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| La IA "no entiende" el caso | Falta la fuente de datos en el contexto | Añade los datos al prompt o conéctalos |
| Correcciones siempre parecidas | La regla falta en el prompt | Convierte cada corrección en una instrucción fija |
| Se pierde el hilo del proceso | Nadie sabe qué versión de la plantilla se usó | Versiona las plantillas y registra la versión usada |
| Resultados inconsistentes | Falta formato fijo | Fija el formato con un ejemplo literal |
| Nadie confía en el flujo | No hay registro ni control visible | Añade el registro y el punto de aprobación |
| El flujo se rompe al cambiar una regla | Reglas repartidas en varios sitios | Centraliza las reglas en el prompt maestro |

## Si algo sale mal

**Si el flujo produce muchas salidas incorrectas:** detén el envío automático y pasa a modo
"borrador" mientras corriges. No sigas acumulando salidas malas en la bandeja del cliente.

**Si alguien pregunta por qué una respuesta dice algo que no era cierto:** el registro debe permitir
reconstruir qué se pidió, con qué datos y quién lo aprobó. Si no puedes reconstruirlo, ese flujo no está listo para producción: ese es el criterio.

**Si el flujo ya no se entiende:** vuelve a escribir el prompt maestro desde cero, en una frase, sin
mirar el archivo. Si no puedes explicarlo, hay que simplificarlo.

## Casos resueltos

### Caso 1: Flujo de las facturas del mes

**Problema.** Cada mes se preparan 40 facturas a partir de los albaranes de reparación. Se hace a
mano y lleva dos jornadas.

**Diseño del flujo.**

| Pieza | Contenido |
| --- | --- |
| Entrada | Carpeta `Albaranes/<mes>` con los albaranes en PDF |
| Preparación | Extraer número, cliente, base e IVA de cada albarán |
| Instrucción | Plantilla `factura-mensual.md` |
| Control | Automático: toda factura debe tener los cuatro campos; humano: revisión de 5 muestras |
| Registro | Fecha, número de albarán, campos extraídos y correcciones |

**Resultado del piloto.** 40 facturas en dos horas de trabajo, con cuatro correcciones. Ese es el
número que importa: cuatro correcciones en cuarenta casos.

**Lo que se aprendió.** La extracción automática no tuvo fallos. El fallo estaba en los nombres de
cliente: cuatro clientes tenían tres nombres distintos en distintos albaranes. Se añadió al prompt la instrucción de "usar el nombre exactamente como aparece en el campo `razón social` del archivo de clientes".

### Caso 2: Flujo de control de stock

**Problema.** Cada lunes hay que contar las piezas del almacén y comparar con el sistema.

**Diseño del flujo.**

1. El modelo genera un **borrador de informe** con el recuento y las diferencias.
2. Una persona **recorre el almacén** con ese borrador y marca las diferencias reales.
3. Las diferencias se corrigen a mano en el sistema.

**Por qué no se automatiza el recuento.** El recuento depende de lo que ve una persona. Pedirle a una
IA que "cuente" el almacén no tiene sentido: no ve el almacén. La parte útil es el **trabajo de comparación y de redacción**, que sí se puede delegar.

**Lo que se aprendió.** Automatiza la parte cognitiva y deja la parte física a las personas. Es el
mismo criterio que usaremos con los agentes: la IA procesa lo que puede leer, la persona decide lo que solo se puede comprobar en el sitio.

### Caso 3: Un flujo que se rompió

**Problema.** El flujo de reclamaciones funcionaba bien y de golpe empezó a responder con datos del
cliente equivocado.

**Diagnóstico.** El archivo `pedidos.csv` cambió de formato: la columna `estado` pasó a llamarse
`estado_actual` y el flujo seguía buscando `estado`. La herramienta devolvía un campo vacío, y el modelo lo rellenaba con su suposición.

**Corrección aplicada.**

1. Se añadió una comprobación al inicio: "si el archivo no tiene las columnas `numero`, `estado` y
`fecha_estimada`, escribe 'formato de datos no reconocido' y termina".
2. Se añadió una regla al prompt: "si un campo viene vacío, no lo deduzcas; escribe 'no disponible'".
3. Se programó un aviso: cuando la herramienta devuelve menos campos de los esperados, se para el
flujo y avisa a una persona.

**Lo que se aprendió.** Un flujo bien diseñado **falla de forma ruidosa**. La frase "no disponible"
salió de la boca del modelo con una regla, pero el peligro real era el campo vacío silencioso. Las comprobaciones automáticas van antes que las reglas de escritura.

## Preguntas frecuentes del lector

**¿Cuántos pasos debe tener un flujo?**
Los justos. Cada paso es un punto donde algo puede fallar y alguien tiene que intervenir. Si un flujo tiene más de siete pasos, casi siempre se puede partir en dos flujos o eliminar un paso.

**¿Qué hago con las tareas que cambian cada mes?**
El flujo se queda igual y cambian los datos de entrada. Si el proceso cambia, se actualiza la plantilla y se versiona. Un flujo que cambia cada semana no es un flujo: es una improvisación organizada.

**¿Cómo sé si un flujo está funcionando?**
Con tres indicadores: tiempo total, número de correcciones humanas y porcentaje de casos que salen bien a la primera. Si el segundo indicador sube, el problema está en las instrucciones o en la fuente de datos, no en las personas.

**¿Puedo compartir un flujo con otra persona?**
Sí, y es la prueba de que está bien documentado. Si otra persona no puede ejecutarlo sin preguntarte nada, el flujo todavía vive en tu cabeza.

## Para profundizar

- Dibuja el flujo de una tarea que ya haces bien a mano, paso a paso, con el tiempo de cada paso.
Convertir un proceso que dominas en un flujo es mucho más fácil que inventar uno nuevo.
- Identifica el paso de tu flujo donde más se equivocan los datos. Ese es el punto donde
necesitas una comprobación automática.
- Prepara el capítulo 5: cuando el flujo se repita muchas veces al mes, tiene sentido moverlo a una
API o a un modelo local.

## Checklist

- [ ] Mi flujo tiene entrada, preparación, instrucción, control y registro.
- [ ] La instrucción maestra está guardada y versionada.
- [ ] Existe al menos un punto de control antes de cualquier acción con efecto.
- [ ] He definido qué datos entran y quién puede ver la salida.
- [ ] He identificado las tareas donde la IA no debe decidir.
- [ ] Mido tiempo, correcciones e incidencias por lote.

## Práctica

**Diseñar el flujo de una tarea repetitiva real (60 minutos)**

1. Elige una tarea que repitas al menos una vez por semana (facturas, resúmenes, respuestas,
inventario, publicaciones).
2. Escribe la frase de resultado: qué obtiene la otra persona y en qué plazo.
3. Lista la entrada exacta: qué archivo, qué carpeta, qué sistema.
4. Escribe el prompt maestro con los seis elementos.
5. Define dos controles (uno automático y uno humano) y qué se registra.
6. Escribe la métrica: cuánto tiempo te lleva hoy y cuánto debería llevar después.
7. Identifica el punto donde el proceso debe detenerse si algo no cuadra.

**Resultado esperado:** una página con el flujo completo, lista para implementarse, y una frase que
explique por qué este flujo es más seguro que "solo pedirle a la IA".

## Mini-test

1. ¿Qué cinco piezas tiene un flujo de trabajo con IA?
2. ¿Por qué el valor está en el procedimiento y no en la respuesta puntual?
3. ¿Qué tipo de control es el más importante y por qué?
4. ¿En qué dos tareas nunca delegarías la decisión a la IA?
5. ¿Cómo mejoras un flujo cuando las correcciones se repiten?

### Soluciones

1. Entrada, preparación, instrucción maestra, control y registro.
2. Porque la respuesta puntual depende de que alguien esté delante y revisando; el procedimiento se
puede repetir, medir, auditar y transferir a otra persona.
3. El humano antes de acciones con efecto real (envío, dinero, datos personales), porque el modelo
no responde por las consecuencias ni conoce el contexto completo del cliente.
4. En decisiones sobre personas (contratación, crédito, sanciones) y en tareas cuyo error no se
puede corregir (transferencias, borrados masivos).
5. Convirtiendo cada corrección repetida en una regla fija del prompt maestro, y añadiendo una
comprobación automática para los errores que se pueden detectar por regla.
