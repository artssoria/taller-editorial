Este anexo acompaña al capítulo 9. Contiene la ficha de fuentes, la guía de estilo de las citas y el
método de verificación que se aplicó a este libro. Sirve como modelo para el registro de fuentes de
tu propio proyecto.

## C.1. Cómo se registra una fuente

Una fuente entra en el registro con ocho datos. Los cinco primeros son obligatorios; sin ellos, la
fuente no existe y cualquier cita a ella es huérfana.

| Campo | Qué se escribe | Ejemplo |
| --- | --- | --- |
| ID | Código corto y único | S-004 |
| Título | Título original del documento | OWASP Top 10 for LLM Applications |
| Editor | Organización que lo publica | OWASP |
| Fecha de publicación | Año o fecha completa | 2025 |
| URL | Enlace al documento | https://owasp.org/... |
| Consultada | Fecha en que se abrió | 2026-02-10 |
| Tipo | Qué clase de documento es | Guía técnica |
| Uso | Para qué se usa en este libro | Riesgos de la IA agéntica |

El ID no se recicla. Si una fuente deja de estar disponible, se marca como retirada y se conserva
su registro: es parte de la historia del texto.

## C.2. Los cinco tipos de fuente y cuándo se usa cada uno

**Documentación oficial.** La referencia para saber cómo funciona algo. Se cita para
comportamientos verificables: qué parámetros acepta una función, qué devuelve un protocolo.

**Guía técnica de un tercero.** Aporta el punto de vista de quien ya ha lidiado con el problema.
Se cita para recomendaciones y riesgos. Se contrasta con la documentación cuando es posible.

**Estándar o especificación.** La fuente de verdad cuando existe. MCP y A2A tienen documentos de
especificación [S-005] [S-006].

**Artículo de investigación.** Útil para cifras y resultados medidos. Se cita con el método: si un
artículo mide sobre un conjunto concreto, el dato se atribuye a ese conjunto.

**Experiencia propia documentada.** Los casos del libro proceden de ejercicios hechos con material
de prueba. Se distinguen de las fuentes externas porque son reproducibles: cualquiera con los
mismos datos obtiene el mismo resultado.

## C.3. Cómo se cita dentro del texto

La regla del libro es sencilla: cada afirmación verificable lleva el código de su fuente entre
corchetes, pegado a la frase que apoya.

```
El catálogo de riesgos recoge la inyección de instrucciones [S-004].
```

Se pueden combinar varios códigos: `[S-004] [S-005]`. La lista de fuentes al final del libro
traduce cada código en un enlace.

### Qué NO se hace

- No se citan fuentes para afirmaciones que no necesitan apoyo: "un buen prompt es corto".
- No se citan dos fuentes si solo una apoya la frase.
- No se inventa una fuente general del tipo "la normativa dice que". Si no hay una fuente
  concreta, la afirmación se reescribe sin pretensión de autoridad o se deja como
  `[PENDIENTE]` hasta localizarla.
- No se citan fuentes que no se han abierto. Una cita heredada de otro documento es una cadena de
  confianza rota.

## C.4. Método de verificación aplicado a este libro

Cada capítulo pasó por el mismo circuito. Se documenta aquí para que puedas auditar el resultado.

### Paso 1. Extracción de afirmaciones

De cada capítulo se listaron las afirmaciones verificables: las que podrían ser comprobadas por
alguien con acceso a la fuente. No se contaron las opiniones, las definiciones del propio autor ni
las instrucciones.

### Paso 2. Contrasto

Cada afirmación se contrastó con su fuente. El resultado posible era de tres tipos:

- **Respaldada**: la fuente dice exactamente eso.
- **Parcial**: la fuente existe y trata el tema, pero no dice exactamente eso. Se reescribió la
  frase para que encaje con lo que la fuente sí dice.
- **Sin respaldo**: no hay fuente que la sostenga. Se eliminó o se sustituyó por una frase que
  remite al documento sin afirmar datos concretos.

### Paso 3. Comprobación de citas

Un validador automático comprueba que todos los códigos citados existen en el registro. Una cita
a un código inexistente bloquea la aprobación del capítulo. Esta comprobación es mecánica y no
sustituye a la lectura.

### Paso 4. Revisión editorial

Una persona leyó el texto buscando tres cosas: frases que suenan más seguras de lo que son,
afirmaciones sobre el futuro y zonas donde el texto promete más de lo que entrega.

## C.5. Registro de fuentes de este libro

Esta es la lista real de fuentes que se usaron al escribir el libro. El detalle completo, con
enlaces y fechas de consulta, está al final del libro y en el archivo `fuentes.json` del proyecto.

| ID | Título | Editor | Fecha | Tipo |
| --- | --- | --- | --- | --- |
| S-001 | The NIST Cybersecurity Framework (CSF) 2.0 | NIST | 2024-02 | Marco de referencia |
| S-002 | NIST SP 800-63B-4: Digital Identity Guidelines | NIST | 2025 | Guía técnica |
| S-003 | Fact Sheet: Implementing Phishing-Resistant MFA | CISA | 2022-08 | Ficha técnica |
| S-004 | OWASP GenAI Security Project (Top 10 for LLM and Agentic Applications) | OWASP Foundation | 2025 | Guía técnica |
| S-005 | Model Context Protocol (MCP) Specification | MCP project | 2026 | Especificación |
| S-006 | Agent2Agent (A2A) Protocol Specification | A2A Protocol project | 2026 | Especificación |
| S-007 | MCP Security Design Considerations | NSA | 2026-03 | Guía técnica |
| S-008 | Draft: Agentic AI Security Best Practices Guide | AI Agent Security Working Group | 2026 | Guía técnica (borrador) |
| S-009 | Content Authenticity Initiative: How it works | CAI | 2025 | Especificación |
| S-010 | C2PA Technical Specification | C2PA | 2026 | Especificación |
| S-011 | The Open Source AI Definition (OSAID) | Open Source Initiative | 2024-10 | Definición |
| S-012 | Open Source and the Future of AI (Research Report 2026) | Linux Foundation | 2026 | Informe |
| S-013 | State of Open Source in AI (Spring 2026) | Hugging Face | 2026 | Informe |

Dos apuntes sobre esta tabla. La fuente S-008 es un borrador de un grupo de trabajo: se cita
como borrador, nunca como norma. Y las fuentes S-005, S-006, S-007, S-010 y S-012 son recientes;
cuando se publique una versión nueva, habrá que revisarlas.

## C.6. Qué hacer cuando una fuente caduca

1. Busca la URL nueva. Si el documento se ha movido pero sigue siendo el mismo, actualiza el
   enlace y anota la fecha de consulta nueva.
2. Si el documento se ha sustituido por una versión distinta, lee la nueva y comprueba si el dato
   que se apoyaba en él sigue siendo válido. A veces ya no lo es.
3. Si el documento ya no existe, busca un sustituto. Si no hay, retira la cita y reescribe la
   frase, o marca el capítulo como pendiente de actualización.
4. Anota el cambio en el registro. Un registro de fuentes sin historial es una lista de enlaces,
   no un registro.

## C.7. Extracto de un registro de fuentes real

```
S-004 | OWASP GenAI Security Project (Top 10 for LLM and Agentic Applications)
      | editor: OWASP Foundation | publicado: 2025 | consultado: 2026-01-01
      | url: https://genai.owasp.org/ | tipo: guía técnica
      | uso: capítulos 6 y 8
```

La línea `uso` es la que responde a la pregunta "por qué esta fuente está aquí". Sin ella, el
registro crece sin criterio.

## C.8. Verificación de afirmaciones sensibles

No todas las afirmaciones se verifican igual. Las que tocan dinero, salud, seguridad o datos
personales llevan un control extra:

1. Dos fuentes independientes, o una fuente oficial.
2. Fecha de publicación en los últimos tres años.
3. El dato se comprueba contra un ejemplo reproducible.
4. En el texto se indica el alcance: "en el caso medido", "según el estándar", "en el ejercicio
   del capítulo".

Una afirmación sobre seguridad sin estas cuatro comprobaciones no entra en el libro. El coste de
una afirmación de seguridad equivocada es mucho mayor que el de un párrafo menos.

## C.9. Qué hacer cuando dos fuentes se contradicen

Ocurre. El procedimiento es:

1. Comprueba que las dos dicen lo mismo y no se contradicen por contexto: una puede hablar de un
   caso concreto y la otra del general.
2. Si la contradicción es real, busca una tercera fuente y comprueba la fecha de publicación.
3. Si la contradicción persiste, escribe la afirmación en el texto de forma que refleje el
  matiz: "según la fuente A, ..., mientras que la fuente B describe ...".
4. No occultar la contradicción. Un texto que elige una de las dos sin decirlo es un texto que
   cherry-picks.

## C.10. Fuentes citadas por capítulo

Este es el recuento real de citas del libro, comprobado con el validador automático. Sirve para
ver de un vistazo qué capítulos se apoyan en fuentes externas y cuáles se apoyan en el trabajo
práctico.

| Capítulo | Fuentes distintas citadas | Citas en el texto | Apoyado en |
| --- | --- | --- | --- |
| 1 | 6 | 6 | S-001, S-005, S-006, S-007, S-008, S-011 |
| 2 | 0 | 0 | Explicación propia y ejercicios |
| 3 | 0 | 0 | Ejercicios con material de prueba |
| 4 | 1 | 1 | S-001 |
| 5 | 0 | 0 | Ejercicios y mediciones propias |
| 6 | 6 | 17 | S-004, S-005, S-006, S-007, S-008, S-012 |
| 7 | 1 | 1 | S-008 |
| 8 | 5 | 13 | S-004, S-007, S-008, S-009, S-010 |
| 9 | 5 | 13 | S-004, S-005, S-007, S-009, S-010 |
| 10 | 0 | 0 | Caso práctico del libro |

Las fuentes que se registran pero no se citan en el texto (S-002, S-003, S-013) se usaron para
preparar el material de los laboratorios. Están en el registro porque son la base de los
ejercicios, no porque el texto las mencione.

Un capítulo sin citas no es un capítulo sin rigor: es un capítulo cuyas afirmaciones se pueden
comprobar con el material del propio ejercicio. Lo importante es que se sepa cuál de los dos
casos es cada uno.
