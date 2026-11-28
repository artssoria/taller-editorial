# Caso práctico: un asistente para taller o pyme y tu plan de 30 días

## Objetivos

- Diseñar un asistente de IA completo para un negocio pequeño, con todas sus piezas.
- Planificar 30 días de adopción con hitos, responsables y riesgos.
- Medir resultados con tres indicadores que cualquier persona pueda calcular.
- Decidir qué escalar, qué ajustar y qué abandonar.

## En palabras simples

Un plan de IA en un taller o en una pyme rara vez falla por la tecnología. Falla por tres motivos: nadie sabe quién hace la revisión, nadie mide el resultado y nadie ha decidido qué hacer cuando una tarea no mejora.

La analogía útil es la de **incorporar una máquina nueva en un taller**. No se cambia el taller entero de golpe. Se prueba con una tarea y se mide si ahorra tiempo. Se corrigen los fallos del proceso. Solo entonces se extiende a la siguiente tarea. Si además se escriben las reglas de seguridad (quién puede usar la máquina, qué datos no se meten y quién la para), el resultado es sostenible.

Este capítulo cierra el libro con un caso completo: un asistente que responde el estado de las reparaciones, y un plan de 30 días para implantarlo con criterio.

## Cómo funciona

### El caso: taller "Manos y Microchips", 6 personas

Problema: llegan unos 40 correos al día preguntando por el estado de una reparación. Cada respuesta manual lleva 6-8 minutos. El taller pierde entre una y dos horas diarias en eso, y las respuestas se demoran.

Datos disponibles: una carpeta de correo `Pendientes` y un archivo `pedidos.csv` con las columnas `numero`, `estado`, `fecha_estimada`, `cliente`.

Restricciones: los datos de clientes no pueden salir de la organización; nadie quiere instalar software complicado; hay una sola persona responsable de enviar (Rosa).

Solución: un asistente que **prepara borradores**; Rosa revisa y envía.

### La arquitectura completa, pieza por pieza

| Pieza | Definición concreta en este caso |
| --- | --- |
| Objetivo | Dejar un borrador de respuesta por cada correo que consulta un pedido, con el estado real y la fecha estimada |
| Entrada | Correos no leídos de la carpeta `Pendientes` |
| Preparación | Extraer el número de pedido (formato `P-XXXX`) |
| Instrucciones | Plantilla `respuesta-estado.md` con rol, contexto, tarea, formato, límites y criterio de calidad |
| Herramientas | `listar_correos` (lectura), `buscar_pedido` (lectura), `crear_borrador` (escritura acotada) |
| Memoria | Tabla `tickets` con id de correo, número de pedido y estado del proceso |
| Aprobaciones | Rosa revisa y envía todos los borradores |
| Registro | Fecha, herramienta, entrada, salida, decisión, resultado |
| Privacidad | Los datos no salen del entorno; el modelo se ejecuta localmente o con contrato de no entrenamiento |
| Revisión del modelo | Mensual: se releen 20 borradores y se cuentan errores |

### Los tres indicadores que cualquier persona puede calcular

| Indicador | Cómo se calcula | Meta a 30 días |
| --- | --- | --- |
| **Tiempo de respuesta** | Hora del primer borrador - hora de entrada del correo | Menos de 30 minutos |
| **Tasa de error** | Borradores con datos incorrectos / borradores revisados | Menos del 5 % |
| **Tiempo liberado** | Minutos de trabajo manual ahorrados por semana | Más de 3 horas |

El tercer indicador es el que convence a un jefe. Se mide de forma simple: antes y después, con la misma tarea, durante dos semanas.

## En la práctica

### El plan de 30 días, semana a semana

**Semana 1 — Preparar (sin IA en producción)**

- Día 1-2: escribir la política de uso de IA de una página (capítulo 8).
- Día 3: inventariar herramientas de IA que ya usa el equipo y datos que manejan (capítulo 1).
- Día 4: redactar el prompt maestro y guardarlo versionado (capítulos 3 y 4).
- Día 5: definir el registro y comprobar que se escribe (capítulo 8).
- **Hito**: prompt maestro aprobado por Rosa y por la persona responsable de datos.
- **Riesgo**: que el prompt sea demasiado largo. *Mitigación*: una página, seis elementos.

**Semana 2 — Probar en papel (sin envío)**

- Día 6-7: 20 casos de prueba con correos reales anonimizados (capítulo 7).
- Día 8: la sesión de límites: sin pedido, pedido inexistente, dos pedidos, datos personales,
instrucción incrustada.
- Día 9: correcciones al prompt; se registra cada corrección como regla.
- Día 10: prueba de resistencia con los seis mensajes maliciosos (capítulo 8).
- **Hito**: 20 casos con al menos 18 correctos y ningún dato inventado.
- **Riesgo**: que el modelo "adivine" el estado. *Mitigación*: regla explícita y verificación de la
salida contra el CSV.

**Semana 3 — Piloto controlado (borradores, sin envío)**

- Día 11: activar el asistente en modo borrador durante 3 días con 10 correos reales.
- Día 12-13: Rosa revisa y corrige; cada corrección se anota con su causa.
- Día 14: ajuste del prompt con las causas de error de la semana.
- **Hito**: tasa de error por debajo del 10 % en los borradores.
- **Riesgo**: que Rosa tarde más en revisar que en escribir. *Mitigación*: comparar tiempos; si
pasa, el flujo no aporta valor y se cambia de tarea.

**Semana 4 — Consolidar y decidir**

- Día 15-17: piloto con el equipo completo; Rosa revisa por lotes.
- Día 18: medir los tres indicadores con datos de las dos semanas anteriores.
- Día 19: escribir el procedimiento definitivo (quién hace qué, con qué plantilla).
- Día 20: reunión de decisión: escalar, ajustar o cancelar.
- **Hito**: procedimiento publicado y primera medición completa.
- **Riesgo**: que el equipo vuelva al correo manual por costumbre. *Mitigación*: quitar el acceso
temporal a la carpeta manual durante el piloto.

### La reunión de decisión: cuatro preguntas

1. ¿Los indicadores mejoran? Si no, **no escalar**: hay que cambiar de tarea o de herramienta.
2. ¿Qué errores se repiten? Cada error repetido es un hueco en las instrucciones o en la fuente.
3. ¿Quién lo mantiene? Un sistema sin responsable se apaga en un mes.
4. ¿Qué ampliamos? La siguiente tarea debe ser adyacente: otro tipo de correo con la misma fuente.

### Qué hacer si el piloto no funciona

No es un fracaso del equipo ni de la IA: es información. Tres salidas posibles:

| Situación | Diagnóstico | Decisión |
| --- | --- | --- |
| La IA falla mucho | El prompt o la fuente no bastan | Cambiar de tarea o de modelo antes de insistir |
| Rosa tarda más revisando | El formato no encaja | Cambiar el formato del borrador |
| Hay errores grave de datos | Falta control o fuente | Volver al modo manual y arreglar el proceso |

### El documento final que queda en la empresa

Al terminar los 30 días, la empresa tiene cinco documentos, y eso es el resultado real:

1. `POLITICA-IA.md`: reglas de uso y datos (una página).
2. `plantillas/respuesta-estado.md`: prompt maestro versionado.
3. `PROCEDIMIENTO.md`: quién hace qué y con qué pasos.
4. `REGISTRO.md` (o tabla en la base de datos): traza de cada ejecución.
5. `INFORME-30-DIAS.md`: indicadores, errores recurrentes y decisiones.

Un negocio pequeño que tiene esos cinco documentos puede mantener el sistema cuando cambia de persona. Ese es el indicador de madurez.

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| Nadie usa el asistente tras dos semanas | Falta tiempo asignado en la agenda | Reservar 20 minutos diarios de revisión |
| Errores en datos de pedido | Fuente desactualizada | Sincronizar el CSV y añadir comprobación de fecha |
| Se respondieron correos sin revisión | El proceso se saltó el control | Bloquear el envío automático y auditar |
| El equipo vuelve al correo manual | El formato del borrador no encaja | Preguntar qué cambiarían del borrador |
| El sistema se apaga sin aviso | No hay responsable | Asignar un responsable y una revisión mensual |
| "La IA no sirve para nada" | Se evaluó con una tarea no adecuada | Volver a medir con otra tarea y otros indicadores |

## Si algo sale mal

**Si durante el piloto sale un dato equivocado a un cliente:** corrige el proceso antes de
continuar. Revisa el registro, identifica el tipo de error, añade la regla, repite la sesión de pruebas y no reanudes hasta que el caso esté cubierto. Un error aislado con corrección rápida es un incidente; tres errores del mismo tipo son un proceso roto.

**Si el equipo no lo adopta:** no es un problema técnico. Pregunta qué les frena. Casi siempre es
tiempo: si revisar cuesta más que escribir, el flujo está mal diseñado (y quizá la tarea no es la adecuada para IA).

**Si el coste de la IA supera el ahorro:** cambia de modelo, reduce el contexto o automatiza solo el
borrador. Recuerda que el coste real incluye el tiempo de revisión.

## Casos resueltos

### Caso 1: Un piloto que no arrancó

**Situación.** El taller decidió probar el asistente de estados. En la primera semana, solo se
procesaron 6 de los 40 correos diarios: nadie se sentaba a revisar los borradores.

**Diagnóstico.** El plan no reservaba tiempo para la revisión. La tarea nueva no estaba en la agenda
de nadie, así que siempre cedía el sitio a lo urgente.

**Corrección aplicada.**

1. Se colgó la revisión como una reunión de 25 minutos a las 9:15, con nombre y reemplazable.
2. Se cambió el objetivo del piloto: de "procesar 40 correos" a "revisar 15 borradores al día".
3. Se creó una alerta cuando quedaban más de 10 borradores sin revisar.

**Resultado.** En la segunda semana se procesaron 28 de 40 correos al día, con un tiempo de revisión
de 40 segundos por borrador.

**Lo que se aprendió.** Un plan que no tiene hora en la agenda no se cumple. La adopción es un
problema de agenda, no de tecnología.

### Caso 2: La decisión de no escalar

Tras un mes, el tiempo de respuesta bajó de 6 horas a 45 minutos. La tasa de error se quedó en el 7 %. El tiempo liberado fue de 2 horas semanales, por debajo del objetivo de 3.
error se quedó en el 7 % y el tiempo liberado fue de 2 horas semanales, por debajo del objetivo de
3.

**Reunión de decisión.** Se responderon las cuatro preguntas:

1. ¿Mejoran los indicadores? Parcialmente: el tiempo sí, el error no.
2. ¿Qué errores se repiten? Tres casos: el archivo de pedidos no se actualiza a tiempo y el agente
responde con el estado anterior.
3. ¿Quién lo mantiene? La persona de administración, sin tiempo asignado.
4. ¿Qué ampliamos? Nada todavía: hay que arreglar el origen de los errores.

**Decisión.** No escalar. Dos acciones: automatizar la actualización del archivo de pedidos y buscar
horario fijo para el mantenimiento. Revisión en dos semanas.

**Lo que se aprendió.** La decisión de no escalar también es un éxito. Un sistema que funciona "a
medias" y se extiende a más tareas multiplica los errores.

### Caso 3: Ampliar a la segunda tarea

**Situación.** Un mes después, el primer asistente es estable: 90 % de acierto y 3,5 horas
liberadas por semana.

**Segunda tarea elegida.** Las respuestas de los proveedores de piezas, que era adyacente: mismo tipo
de fuente, mismo tipo de destinatario, misma revisión.

**Lo que se reutilizó.** La estructura completa: objetivo, herramientas con alcance, control humano,
registro, plantilla, sesión de pruebas.

**Lo que hubo que rehacer.** La plantilla de instrucciones, la lista de casos límite y la formación
de quien revisa. Eso es normal: reutilizar el armazón, rehacer el contenido.

**Lo que se aprendió.** La segunda tarea sale más rápida que la primera porque la estructura ya
existe. Ese es el argumento real a favor de los procesos documentados.

## Preguntas frecuentes del lector

**¿Y si no tengo tiempo para un plan de 30 días?**
Reduce el alcance: una sola tarea, una sola persona y un solo indicador. Un piloto de dos semanas con una métrica ya aporta información. Lo que no funciona es el plan completo sin tiempo.

**¿Qué hago si el jefe quiere resultados en una semana?**
Propón el piloto de una semana con un criterio de éxito claro y un límite de riesgo: nada de envío automático. Es más rápido y no genera sustos.

**¿Conviene que varias personas usen el mismo asistente?**
Sí, pero con una plantilla común y un registro compartido. Cada persona con su versión duplica los errores y multiplica las correcciones.

**¿Cuándo hay que repetir el plan desde cero?**
Cuando cambia la tarea, la fuente de datos o la estructura del equipo. Si solo cambian los detalles, basta con actualizar la plantilla y la sesión de pruebas.

## Cierre del libro

Este libro ha recorrido un camino. Primero, qué es la IA y qué no es. Después, cómo hablarle y cómo convertir un buen prompt en un procedimiento. Luego, cómo pasar de los procedimientos a los sistemas que actúan. Y de ahí a los controles que evitan los daños. El último capítulo ha unido todo eso en un plan con fechas, responsables y métricas.

Si solo te quedas con una idea, que sea esta: **la IA no sustituye tu criterio; lo amplifica**. En las manos de alguien que verifica, multiplica la capacidad de un equipo pequeño. En las manos de alguien que no verifica, multiplica los errores con la misma rapidez. Ese es el motivo de todo lo que has leído: los controles no son burocracia, son la condición para que la herramienta rinde.

Ahora empieza lo importante: elige una tarea de tu semana, mide cuánto tiempo te cuesta hoy y aplica el plan del capítulo 10 a ese caso concreto. Un piloto pequeño y medido teaches más que un plan perfecto sobre el papel.

## Checklist

- [ ] He definido el asistente con objetivo, herramientas, permisos, control y registro.
- [ ] He calculado los tres indicadores (tiempo, error, tiempo liberado).
- [ ] Mi plan de 30 días tiene hitos, responsables y riesgos con mitigación.
- [ ] He definido la reunión de decisión y sus cuatro preguntas.
- [ ] He definido qué pasa si el piloto no funciona.
- [ ] Sé qué cinco documentos deben quedar en la empresa al final.

## Práctica

**Plan de 30 días para tu negocio (90 minutos)**

1. Elige una tarea repetitiva real de tu trabajo y describe el problema en una frase con su coste
actual en tiempo.
2. Define el asistente: objetivo, entrada, herramientas, permisos, control, registro.
3. Calcula los tres indicadores y sus metas.
4. Escribe el plan semana a semana con hitos, responsables y al menos dos riesgos con mitigación.
5. Escribe las cuatro preguntas de la reunión de decisión.
6. Enumera los cinco documentos que quedarán al final y quién los firma.
7. Presenta el plan a una persona de tu organización y pide una crítica: ¿qué parte no es realista?

**Resultado esperado:** un plan de 30 días en una o dos páginas, con una persona de tu organización
que te ha señalado al menos un punto poco realista. Ese punto es el que te habría costado el proyecto.

## Mini-test

1. ¿Por qué fallan los planes de IA en las pyme?
2. ¿Cuáles son los tres indicadores del caso y cómo se calculan?
3. ¿Qué diferencia a un piloto en modo borrador de uno en producción?
4. ¿Qué cuatro preguntas se hacen en la reunión de decisión?
5. ¿Qué cinco documentos deben quedar en la empresa?

### Soluciones

1. Porque nadie define quién revisa, nadie mide el resultado y nadie decide qué hacer cuando una
tarea no mejora.
2. Tiempo de respuesta (hora del primer borrador menos hora de entrada), tasa de error (borradores
incorrectos sobre borradores revisados) y tiempo liberado (minutos manuales ahorrados por semana).
3. Que en modo borrador el asistente no envía nada y una persona revisa todos los resultados; en
producción, parte del proceso ya es automático con control por lotes.
4. ¿Mejoran los indicadores? ¿Qué errores se repiten? ¿Quién mantiene el sistema? ¿Qué ampliamos
después?
5. La política de uso de IA, el prompt maestro versionado, el procedimiento, el registro y el
informe de 30 días.

## Cierre: las diez ideas que te llevas

1. La IA generativa es un becario rápido: memoria grande, criterio limitado.
2. Verifica siempre: la misma seguridad con la que te avisaron de una fuente, la necesitas para una
respuesta de IA.
3. Un prompt es un encargo: rol, contexto, tarea, formato, límites y criterio de calidad.
4. El valor está en el procedimiento, no en la respuesta puntual.
5. Guarda los prompts separados del modelo y podrás cambiar de proveedor sin perder trabajo.
6. Un agente tiene manos: ahí está el riesgo y el control.
7. Herramientas específicas, permisos mínimos, aprobación humana para lo irreversible.
8. El registro no es opcional: sin traza no hay auditoría ni mejora.
9. Verifica los datos contra la fuente primaria y registra fecha y enlace.
10. Empieza por una tarea, mide, y decide con datos: escalar, ajustar o cancelar.
