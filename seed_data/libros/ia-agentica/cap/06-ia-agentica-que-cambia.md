# IA agéntica: qué cambia realmente

## Objetivos

- Explicar las cuatro capacidades que convierten un chat en un agente.
- Diferenciar con precisión un chat, un flujo automatizado y un agente.
- Reconocer los riesgos que introduce la autonomía.
- Explicar para qué sirven los protocolos MCP y A2A.

## En palabras simples

Un agente es un sistema que **recibe un objetivo y decide los pasos**. La diferencia con un chat no está en lo inteligente que sea el modelo, sino en que tiene **manos**.

Piensa en la diferencia entre pedirle a alguien que te traduzca un texto (chat) y delegarle la traducción de 200 documentos, con la instrucción de enviarlos al destino correspondiente (agente). En el primer caso, la persona trabaja y te entrega. En el segundo, la persona decide, abre archivos, usa el corrector, comprueba nombres y envía.

Esa palabra, **envía**, es la que cambia todo. Un agente puede producir efectos reales: mandar un correo, borrar un archivo, comprar una entrada, mover dinero. Por eso, la historia de los agentes es la historia de la **delegación de autoridad**: se delega una tarea, y con ella se delega un poder.

La analogía más precisa es la de un **becario competente con acceso a tus cuentas**. Es rápido, no está de mal humor, lee las instrucciones y hace lo que le pides. Pero no sabe el contexto que tú tienes en la cabeza, no conoce a tus clientes y no cargará con las consecuencias.

## Cómo funciona

Un sistema agéntico tiene cuatro capacidades:

1. **Percepción**: recoge información del entorno (archivos, correo, web, sensores).
2. **Planificación**: decide qué pasos seguir y en qué orden.
3. **Acción**: usa herramientas que producen efectos (API, scripts, correo, base de datos).
4. **Memoria**: conserva el estado entre pasos y entre ejecuciones.

La **acción** es la diferencia con todo lo demás que hemos visto hasta ahora. Y como toda acción, tiene que estar gobernada.

### Las herramientas y sus permisos

Una herramienta es una función que el agente puede invocar. Cada una debería declararse con:

| Campo | Ejemplo | Por qué importa |
| --- | --- | --- |
| Qué hace | "Envía un correo" | Para que la persona entienda el efecto |
| Qué datos toca | "Borrador de la carpeta Salidas" | Para acotar el alcance |
| Nivel de riesgo | Bajo / medio / alto | Para decidir si necesita aprobación |
| Reversibilidad | Reversible / irreversible | Un borrado no tiene vuelta atrás |
| Registro | Se guarda entrada, salida y hora | Para poder auditar después |

Las herramientas se conectan a los modelos mediante protocolos abiertos.

- **MCP** (Model Context Protocol) conecta un modelo con servidores de herramientas, recursos y plantillas [S-005].
- **A2A** (Agent2Agent) conecta agentes distintos entre sí. Usa tarjetas de agente que describen qué sabe hacer cada agente y cómo se autentica [S-006].

El software libre ya es una capa de esta pila. Los protocolos y los proyectos abiertos forman parte de la infraestructura de IA [S-012].

### Tres tipos de automatización que se confunden

| Tipo | Quién decide los pasos | Herramientas | Ejemplo |
| --- | --- | --- | --- |
| Chat | Tú | Ninguna | Preguntas y responde |
| Flujo automatizado | El programa | Sí, en orden fijo | Cada lunes, genera el informe de ventas |
| Agente | El modelo, en runtime | Sí, eligiendo cuáles y cuándo | "Organiza mis correos de ayer y responde a los urgentes" |

Los flujos automatizados son **más fiables** que los agentes para tareas repetitivas. No siempre "más IA" es "mejor": si el proceso es fijo, un flujo con un modelo en un solo paso gana en fiabilidad, en coste y en auditabilidad.

### El mapa de riesgos propio de la autonomía

El catálogo de riesgos para aplicaciones con modelos y agentes recoge dos riesgos aquí: la inyección de instrucciones y el uso indebido de herramientas [S-004]. En lenguaje llano:

| Riesgo | Qué pasa | Control |
| --- | --- | --- |
| Inyección de instrucciones | Un documento o correo manipula al agente | Tratar todo contenido externo como datos, nunca como instrucciones |
| Exfiltración | El agente envía datos sensibles a un destino no previsto | Permisos por herramienta y por destino; prohibition de salida por defecto |
| Herramienta demasiado poderosa | Una acción pequeña tiene consecuencias grandes | Herramientas específicas, no un "ejecuta cualquier cosa" |
| Credencial reutilizada | Se comparte un token entre servicios | Gestión de credenciales por herramienta, sin reenvío [S-007] |
| Acción sin traza | Nadie sabe qué hizo el agente | Registro obligatorio de invocaciones [S-008] |

## En la práctica

### Antes de permitir acciones: la prueba de los cinco filtros

Para cada herramienta que quieras conceder:

1. **¿Es de solo lectura?** Empieza por ahí. Leer es más fácil de revertir que escribir.
2. **¿El alcance es acotado?** Correo de una carpeta concreta, no todo el buzón.
3. **¿Es reversible?** Si borra o envía, necesita aprobación humana o un periodo de prueba.
4. **¿Deja rastro?** Registro con entrada, salida, marca de tiempo y responsable.
5. **¿Quién la aprueba?** Una persona concreta, no "el sistema".

### Un agente con buen criterio: el ejemplo del correo

**Lo que no quieres**: un agente con acceso total al buzón que responde a lo que le parece.

**Lo que sí funciona**:

| Nivel | Configuración |
| --- | --- |
| Herramientas de lectura | Listar y leer correos de la carpeta "Pendientes" |
| Herramientas de escritura | Crear borradores (nunca enviar) |
| Datos accesibles | Solo los del cliente en cuestión |
| Memoria | El estado del ticket, en una base de datos, no en la conversación |
| Aprobación | Una persona revisa y envía |
| Traza | Registro de qué leyó, qué redactó y por qué |

### Cuándo NO construir un agente

- Si la tarea se puede resolver con un flujo de un paso, usa un flujo.
- Si no puedes medir el resultado, no automatices decisiones.
- Si las acciones son irreversibles y no hay un proceso de reversión, no las delegues.
- Si nadie va a revisar el registro, no actives el agente: un agente sin supervisión es una
máquina que trabaja sin que nadie pueda explicar lo que hizo.

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| "El agente no hace lo que le pido" | Objetivo ambiguo | Define criterio de éxito y ejemplos de resultado esperado |
| Se inventa datos de negocio | No tiene la fuente y no se lo impide | Conecta la fuente y da una salida para el caso "no encontrado" |
| Envía cosas que no debía | La herramienta lo permite | Quita permisos de escritura; deja solo borradores |
| Alguien inyectó instrucciones en un correo | Contenido externo tratado como instrucciones | Aísla el contenido en un bloque de datos y añade una regla explícita |
| Va muy lento | Exceso de pasos y llamadas | Reduce el alcance del objetivo y agrupa herramientas |
| Nadie sabe qué hizo | Sin registro | Activa el registro antes de dejarlo trabajar solo |

## Si algo sale mal

**Si el agente hizo algo incorrecto:** detén la ejecución, conserva el registro completo (herramienta,
entradas, salidas, hora) y corrige el alcance de permisos antes de relanzar. Sin registro, la investigación es casi imposible.

**Si el agente se comporta de forma distinta cada vez:** no es "personalidad", es variabilidad. Fija
el modelo, reduce el número de herramientas disponibles para esa tarea y añade reglas más específicas. Un agente con 20 herramientas disponibles y 3 reglas ambiguas se comporta peor que uno con 4 herramientas y 10 reglas concretas.

**Si alguien propone dar "acceso total" para que el agente "sea más útil":** ese es el momento de recordar dos controles. El principio de mínimo privilegio y la trazabilidad. La guía de seguridad para aplicaciones agéntica los señala como críticos [S-008]. El acceso total no aumenta la utilidad. Aumenta la superficie de error.

## Casos resueltos

### Caso 1: Un chat que parece un agente

**Situación.** Una herramienta de la empresa "responde a los correos automáticamente". Los usuarios
creen que el sistema "piensa" y "decide".

**Análisis.** El sistema ejecuta siempre la misma secuencia: leer el correo, buscar el pedido, elegir
una plantilla según la categoría, enviar. La decisión no se toma en tiempo de ejecución.

| Criterio | Chat | Flujo | Agente |
| --- | --- | --- | --- |
| Quién elige los pasos | La persona | El programa | El modelo |
| Herramientas | No | Sí, fijas | Sí, a elección |
| Puede improvisar | No | No | Sí |
| Puede tener permisos | No | Sí | Sí |

**Conclusión.** Es un flujo. La diferencia importa porque un flujo se depura mirando su código y un
agente, mirando su registro.

**Acción.** Se cambió el nombre interno de la herramienta para que nadie la llamara "agente". Nombrar
bien las cosas evita expectativas equivocadas.

### Caso 2: "El agente necesita más permisos"

**Situación.** El agente de pedidos funciona, pero se equivoca a menudo con los pedidos que tienen
varias líneas. El equipo propone darle acceso a la tabla completa para "que lo entienda mejor".

**Diagnóstico.** El problema no es de permisos: es de diseño de la herramienta. `buscar_pedido`
devuelve un único registro, y cuando un pedido tiene varias líneas, el agente mezcla los datos.

**Solución aplicada.**

1. Se cambia la herramienta: ahora acepta un pedido y devuelve todas sus líneas con un esquema fijo.
2. Se añade una regla al prompt: "si el pedido tiene más de una línea, menciona cada una por
separado".
3. Se prueban de nuevo los casos con pedidos de varias líneas.

**Lo que se aprendió.** Casi todas las peticiones de "más permisos" son, en realidad, peticiones de
"mejores herramientas". Es más barato y más seguro arreglar la herramienta.

### Caso 3: MCP y A2A explicados con una analogía

**Situación.** Un colleague pregunta por qué hay dos protocolos y para qué sirve cada uno.

**Analogía.**

- **MCP** es como un **USB-C para herramientas**. Un mismo modelo se enchufa a muchos programas:
tu correo, tu gestor de tareas, tu base de datos. La especificación define cómo se presenta cada herramienta y cómo se pide permiso [S-005].
- **A2A** es como un **acuerdo entre dos empresas**: un agente publicita sus capacidades con una
"tarjeta de agente" y otro puede contratarlo para una tarea, indicando quién es y cómo se autentica [S-006].

**Consecuencia práctica.** Un buen diseño usa MCP para conectar un agente con tus herramientas y A2A
solo cuando hay dos organizaciones o dos equipos con agentes distintos. Montar A2A para un proceso interno es como poner un contrato entre dos desks de la misma oficina.

## Preguntas frecuentes del lector

**¿Un agente es siempre mejor que un chat?**
No. Es mejor cuando la tarea tiene varios pasos y un resultado verificable. Es peor cuando la tarea es una sola frase o cuando el error es caro.

**¿Cuántas herramientas debería tener un agente?**
Las justas para la tarea. Un agente con tres herramientas muy específicas funciona mejor que uno con veinte, porque cada herramienta añade una decisión y una posibilidad de error.

**¿Los agentes pueden aprender de los errores?**
Depende de la memoria que implementes. Si el resultado de una ejecución se guarda y vuelve a alimentar al prompt, el sistema mejora. Si no se guarda, cada ejecución empieza de cero y el sistema no mejora nunca.

**¿Existe un estándar único para construir agentes?**
No todavía, y hay varios proyectos compitiendo. Lo que sí existen son protocolos de conexión como MCP y de comunicación entre agentes como A2A [S-005] [S-006]. El software libre es una parte importante de esa infraestructura [S-012].

## Para profundizar

- Describe en voz alta cómo sería un agente para tu tarea. Si en la descripción no queda claro qué
herramientas necesita, todavía no está listo para construir.
- Escribe la lista de herramientas de tu agente y revisa cada una: ¿qué puede hacer que no debería?
- Continúa con el capítulo 7: es hora de montar uno y probarlo de verdad.

## Checklist

- [ ] Sé explicar qué diferencia a un agente de un chat y de un flujo automatizado.
- [ ] He enumerado las cuatro capacidades (percepción, planificación, acción, memoria).
- [ ] Cada herramienta tiene alcance, riesgo, reversibilidad y registro.
- [ ] Empiezo por herramientas de solo lectura.
- [ ] Las acciones irreversibles requieren aprobación humana.
- [ ] Existe registro de cada invocación.
- [ ] Sé cuándo NO construir un agente.

## Práctica

**Comparar chat, flujo y agente en la misma tarea (60 minutos)**

1. Elige una tarea: "responder a los correos de los clientes Asking por el estado de su pedido".
2. **Versión chat**: pide un borrador de respuesta y anota cuánto tiempo tardas y qué te falta.
3. **Versión flujo**: escribe un procedimiento de 4 pasos (leer, buscar el pedido, redactar con
plantilla, dejar en borradores) con un control humano al final. Anota el tiempo y los puntos de fallo.
4. **Versión agente**: enumera las herramientas necesarias (leer carpeta, consultar API de pedidos,
crear borrador), sus permisos y su registro. No lo implementes: solo el diseño.
5. **Compara** en una tabla: tiempo, puntos de fallo, auditabilidad, riesgo, coste de puesta en
marcha.
6. **Decide** cuál usarías para un negocio de 5 personas y justify en tres líneas.

**Resultado esperado:** una tabla comparativa y una decisión argumentada. Si tu respuesta es "el
flujo", esa es una respuesta profesional y probablemente la más rentable.

## Mini-test

1. ¿Cuáles son las cuatro capacidades de un agente?
2. ¿Por qué las herramientas son el punto crítico de seguridad?
3. ¿Qué diferencia a un flujo automatizado de un agente?
4. ¿Para qué sirve MCP y para qué A2A?
5. ¿Por qué el acceso total a herramientas "no es más útil"?

### Soluciones

1. Percepción, planificación, acción y memoria.
2. Porque son las que producen efectos reales; el modelo solo propone y el andamiaje concede
permisos. La superficie de riesgo está en las herramientas [S-007].
3. En el flujo los pasos los decide el programa y se ejecutan siempre en el mismo orden; en el agente
los decide el modelo en tiempo de ejecución según la situación.
4. MCP conecta modelos con herramientas y recursos; A2A permite que agentes distintos se
descubran y colaboren mediante tarjetas de agente [S-005] [S-006].
5. Porque aumenta el número de acciones posibles y, con ello, la superficie de error y el impacto
de un fallo; el mínimo privilegio es un control crítico [S-008].
