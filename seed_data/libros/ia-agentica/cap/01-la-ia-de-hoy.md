# La IA de hoy: un mapa para el lector

## Objetivos

- Explicar en una frase qué es un modelo de lenguaje y qué problema resuelve.
- Distinguir tres cosas que se llaman "IA": IA aplicada, IA generativa y sistema agéntico.
- Identificar los límites de la herramienta de IA que ya usas en tu trabajo.
- Decidir, para una tarea concreta, si conviene usar IA o no.

## En palabras simples

Piensa en un modelo de lenguaje como un **becario muy rápido que ha leído muchísimo**. Sabe responder casi cualquier pregunta por escrito, redacta, resume, traduce y explica. Pero tiene dos limitaciones importantes: **no sabe lo que no ha visto** (no consulta internet por su cuenta) y **no distingue con fiabilidad entre lo que recuerda y lo que se inventa**.

La analogía más útil es la del **bibliotecario que responde de memoria**. Si le preguntas por un libro que leyó, será preciso y te citará páginas. Si le preguntas por un libro que nunca existió, te dará una ficha completa, con título, autor y año, inventada. Lo hace con el mismo tono seguro en ambos casos. Por eso una respuesta de IA hay que **verificarla**, igual que una fuente citada sin leer.

De ahí salen las tres categorías que usaremos en todo el libro:

| Categoría | Qué hace | Ejemplo cotidiano |
| --- | --- | --- |
| IA aplicada | Resuelve una tarea concreta con reglas y modelos | Filtro de spam del correo |
| IA generativa | Produce texto, imagen, audio o código a partir de una instrucción | Resumir una reunión en tres viñetas |
| Sistema agéntico | Combina un modelo con herramientas y decide varios pasos por su cuenta | Buscar en tus correos, resumir y redactar la respuesta |

La mayoría de las personas que hoy dicen "uso IA" están en la fila del medio. La fila del abajo —el agente— es nueva, útil y, sobre todo, **la que introduce riesgos nuevos**, porque un agente no solo escribe: también **actúa**.

## Cómo funciona

La diferencia entre un chat y un agente se puede explicar con una analogía de oficina:

- **Un chat** es como pedirle advice a un compañero: te responde. Si necesita mirar un archivo, te
lo dice y te lo entrega para que lo mires tú.
- **Un agente** es como delegar un encargo: le das el objetivo y las herramientas (leer el correo,
buscar en una carpeta, escribir a un calendario, enviar un mensaje) y él decide el orden de los pasos.

Para que esa delegación sea segura, hay que entender tres capas:

1. **El modelo.** Aporta el lenguaje y el razonamiento. No tiene permisos por sí mismo.
2. **Las herramientas.** Son las acciones que el agente puede ejecutar de verdad: consultar una API,
mover un archivo, enviar un correo. Aquí es donde aparecen los efectos irreversibles.
3. **El andamiaje.** Es el código y la configuración que rodea al modelo: qué herramientas existen,
qué datos puede leer, qué acciones requieren aprobación humana y qué queda registrado.

Si borras la tercera capa y dejas el modelo con acceso directo a herramientas y datos, no tienes un asistente: tienes un riesgo. La guía de prácticas de seguridad para IA agéntica de la que parte este libro insiste precisamente en separar ambos planos y en dejar traza de cada invocación [S-008].

La mesa de trabajo de la IA generativa actual tiene, además, un rasgo propio. Los datos de contexto y las herramientas se conectan mediante protocolos abiertos como MCP [S-005]. La comunicación entre agentes se hace con A2A [S-006]. Eso permite que un mismo modelo se conecte a muchos sistemas. Pero también significa que **la seguridad ya no depende solo del modelo**. Depende de cada servidor de herramientas al que se le da acceso [S-007].

## En la práctica

Antes de usar IA en una tarea real, dedica diez minutos a este mapa. Es el ejercicio que te ahorra los errores más caros.

1. **Escribe la tarea en una frase.** Por ejemplo: "resumir las quejas de clientes de la semana".
2. **Marca el material que se necesita.** ¿Está en tu ordenador? ¿En un correo? ¿En un sistema
al que hay que conectarse? Anota de dónde sale cada dato.
3. **Detecta el riesgo principal.** El riesgo casi nunca es "el texto queda feo". Suele ser:
   - se filtra información confidencial;
   - se publica algo sin que nadie lo revise;
   - se toma una decisión automática con efecto sobre una persona;
   - se pierde la trazabilidad de quién hizo qué.
4. **Decide el nivel de autonomía.** De menos a más:
   - *Sugerir*: la IA propone, tú decides y escribes.
   - *Borrador*: la IA redacta, tú corriges y apruebas.
   - *Ejecutar*: la IA usa herramientas con permiso y registro.
5. **Elige la herramienta.** Interfaz de chat para explorar; API cuando el proceso es repetitivo y
medible; modelo local cuando los datos no pueden salir de tu equipo (lo veremos en el capítulo 5).

Una tabla de decisión sencilla:

| Si el error... | Entonces usa |
| --- | --- |
| Solo incomoda (texto mal redactado) | IA generativa con revisión rápida |
| Afecta a un cliente (dato personal, precio) | IA generativa + revisión humana obligatoria |
| Ejecuta acciones (correo, ventas, borrados) | Sistema agéntico con permisos mínimos y aprobación |
| Usa datos clasificados o personales sensibles | Modelo local o proceso sin IA |

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| "La IA no conoce mi empresa" | No tiene acceso a tus datos y no lo va a inventar | Pega solo el fragmento necesario o conéctala a la fuente |
| "Me dio datos inventados" | Está completando el patrón en lugar de comprobar | Pide fuentes verificables y valida cada dato sensible |
| "Las respuestas cambian cada vez" | Es Sampling aleatorio, no un fallo | Fija la temperatura o guarda una versión buena como plantilla |
| "Se riega cuando le pongo un rol" | Le diste un rol sin contexto ni tarea | Usa el patrón rol + contexto + tarea + formato + límites |
| "Se manda todo a internet" | La cuenta usa functions activadas por defecto | Revisa las conexiones y el uso de datos del proveedor |

## Si algo sale mal

**Si la IA ha dado información falsa en un documento de trabajo:** no borres el archivo. Anota qué
afirmación era incorrecta, vuelve a la fuente original (la documentación oficial, el registro público, el contrato) y corrige. Registrar el error sirve para dos cosas: para el documento y para tu equipo.

Si has pegado datos confidenciales por error, actúa en este orden. Primero, cambia la clave o revoca el acceso de la sesión. Segundo, avisa a la persona responsable de los datos. Tercero, elimina el contenido según el procedimiento de tu empresa. Actuar rápido reduce el alcance del problema.
inmediatamente, avisa a la persona responsable de los datos en tu organización y elimina el contenido según el procedimiento de tu empresa. Actuar rápido reduce el alcance del problema.

**Si la herramienta se comporta raro:** registra la conversación, anota el modelo y la fecha, y prueba
la misma instrucción en otra herramienta. Si funciona en una y no en otra, el problema está en la configuración, no en tu cabeza.

## Casos resueltos

### Caso 1: "Necesito resumir los correos de los clientes"

**Situación.** Llega una persona de ventas que pide un resumen diario de los correos de clientes
para contárselo a su jefe.

**Error habitual.** Aceptar el encargo tal cual y pegarle treinta correos en un chat.

**Solución aplicada.**

1. Se pregunta para qué es el resumen: para decidir qué llamadas hacer o para un informe. La
respuesta cambia todo: si es una decisión de prioridades, el resumen debe estar ordenado por urgencia, no por fecha.
2. Se revisa el material: los correos traen datos personales (teléfonos, direcciones). El resumen
solo necesita tres campos: cliente, asunto y qué pide.
3. Se elige la herramienta: como es una tarea diaria y repetitiva, se diseña un flujo, no un chat.
4. Se define el control: la persona de ventas lee el resumen antes de usarlo.
5. Se registra la fuente: cada línea del resumen apunta al correo original, para poder verificar.

**Qué se aprendió.** La pregunta que faltaba no era técnica: era de uso. Sin la respuesta a
"¿para qué?", cualquier configuración es una apuesta.

### Caso 2: "El sistema responde solo, ¿es un agente?"

**Situación.** Una empresa ha instalado una herramienta que redacta respuestas de soporte y las
envía al cliente sin que nadie las lea.

**Análisis.**

| Pregunta | Respuesta |
| --- | --- |
| ¿El sistema decide pasos? | No: sigue una regla fija, una plantilla por tipo de consulta |
| ¿Usa herramientas? | Sí: consulta la base de datos y envía el correo |
| ¿Quién aprueba? | Nadie |
| ¿Deja registro? | Sí, pero solo del envío |

**Conclusión.** No es un agente: es un flujo automatizado. Eso no lo hace seguro. Un flujo que envía
sin revisión tiene el mismo riesgo de daño que un agente, pero sin la trazabilidad de las decisiones y con menos capacidad de detenerse.

**Acción.** Se añade una revisión por lote: la persona de soporte revisa 30 resúmenes una vez al día
y marca los que se pueden enviar. Con esa modification, el sistema pasa a ser aceptable.

### Caso 3: "Pegalé el listado de clientes en la herramienta"

**Situación.** Alguien pegó en un chat público una hoja con 80 clientes, sus teléfonos y sus
pedidos, para pedir un resumen.

**Pasos seguidos.**

1. Se eliminó el mensaje de la conversación, si el servicio lo permite.
2. Se cambió la contraseña de la cuenta y se cerraron las sesiones abiertas.
3. Se avisó a la persona responsable de los datos en la organización.
4. Se escribió una nota en el registro de incidentes: qué dato salió, cuándo y a dónde.
5. Se añadió una regla nueva al procedimiento: "las hojas de clientes se anonimizan antes de
pegarlas; solo se pegan los campos necesarios".

**Qué se aprendió.** Borrar el mensaje no deshace el envío. La única medida que reduce el daño de
verdad es cambiar las credenciales, y conviene hacerlo en los primeros minutos.

## Preguntas frecuentes del lector

**¿La IA va a sustituir a mi trabajo?**
En las tareas de este libro, la IA sustituye la parte repetitiva y quien revisa el resultado pasa a ser el trabajo interesante. El riesgo real es otro: que nadie entienda el proceso cuando la herramienta no esté disponible. Por eso este libro insiste en escribir el procedimiento.

**¿Y si la herramienta que uso no tiene documentos en español?**
Many proveedores ofrecen sus interfaces solo en inglés. En ese caso, escribe tus instrucciones en inglés técnico: los modelos lo entienden igual o mejor, y tú puedes guardar tus plantillas en un archivo con las dos versiones.

**¿Hay alguna IA "segura" por completo?**
No. Las medidas de seguridad de las organizaciones se organizan en torno a identificar activos, protegerlos y detectar incidentes [S-001]. La herramienta cambia; el método de razonar sobre riesgos no.

**¿Y si mi empresa no tiene datos ordenada?**
Entonces la IA no puede ayudar mucho, y ese es el primer trabajo real: ordenar los datos. Un flujo de IA sobre datos desordenados produce respuestas desordenadas a escala.

## Para profundizar

- Escribe tu propia respuesta a la pregunta "qué tareas de mi semana son repetitivas y verificables".
Esa lista es tu punto de partida.
- Lee el capítulo 8 antes de permitir que cualquier sistema use herramientas con efectos reales.
- Anota en una tabla las tres tareas que más tiempo te consumen y clasifícalas con la tabla de
decisión del capítulo. Volveremos a esta tabla en el capítulo 10.

## Checklist

- [ ] Sé capaz de explicar en una frase qué es un modelo de lenguaje.
- [ ] Distingo IA aplicada, IA generativa y sistema agéntico.
- [ ] He identificado qué datos necesita la tarea y de dónde salen.
- [ ] He elegido el nivel de autonomía adecuado (sugerir, borrador, ejecutar).
- [ ] Sé quién revisa la salida antes de que llegue a un cliente.
- [ ] Tengo claro qué no debo pegar en una herramienta de IA.

## Práctica

**Mapa de herramientas de IA de tu equipo (45 minutos)**

1. Escribe la lista de herramientas de IA que usa tu organización: chat web, plugin en el correo,
integración en el ERP, asistente integrado en el navegador.
2. Para cada una, anota: qué datos maneja, quién puede usarla y si sus respuestas se revisan.
3. Marca con una cruz las que usan datos de clientes, precios,contracts o datos personales.
4. Escribe una pregunta para tu responsable: "¿cuál es la política para usar IA con datos de
clientes?".

**Resultado esperado:** una tabla de 4 a 8 filas y una pregunta clara. Esta tabla es el punto de
partida del capítulo 8 (seguridad) y del plan de 30 días del capítulo 10.

## Mini-test

1. ¿Por qué una IA puede dar datos que no existen?
2. ¿Cuál es la diferencia entre un chat y un agente?
3. ¿Qué tres capas tiene un sistema agéntico?
4. ¿Qué tarea NO delegarías a una IA sin revisión humana?
5. ¿Por qué un modelo con pesos "abiertos" no es necesariamente software libre?

### Soluciones

1. Porque genera texto Statisticalmente plausible a partir de lo que ha visto, no consulta una fuente
en ese momento; si no conoce el dato, lo completa con un patrón creíble.
2. El chat responde; el agente además usa herramientas y decide varios pasos, con capacidad de
provocar efectos reales.
3. El modelo (razonamiento y lenguaje), las herramientas (acciones y datos) y el andamiaje
(permisos, registro, control humano).
4. Cualquier decisión o comunicación que afecte a un cliente, sus datos, sus precios o sus
derechos: una IA no responde por el resultado.
5. Porque la definición de software libre exige libertad de uso, modificación y redistribución
también sobre los datos y los parámetros del modelo, no solo sobre el código [S-011].
