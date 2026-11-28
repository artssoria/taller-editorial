Este anexo propone seis ejercicios adicionales para practicar sin tocar datos reales. Cada uno
tiene un enunciado, un material de trabajo, un resultado esperado y una pregunta que obliga a
reflexionar. Están pensados para hacerlos en una tarde.

## D.1. Ejercicio: el detector de contexto perdido

**Material.** Un documento de cuatro páginas: el manual de mantenimiento de un equipo.

**Consigna.** Pide al modelo un resumen de cinco viñetas. Después pide un resumen de cinco
viñetas, pero con la segunda mitad del documento pegada en lugar de la primera.

**Resultado esperado.** Los dos resúmenes coinciden en forma, pero el segundo contiene datos del
final del manual que no aparecen en el primero, aunque la pregunta es idéntica. Si el modelo
responde igual, es porque detectó que la pregunta era ambigua.

**Pregunta.** ¿Qué tendrías que añadir a la instrucción para que las dos respuestas sean
comparables?

**Idea clave.** Un cambio de contexto sin cambio de pregunta produce una respuesta distinta. Para
comparar, hay que fijar el contexto o cambiar los dos a la vez.

## D.2. Ejercicio: el presupuesto invisible

**Material.** Tres textos de 100, 1.000 y 10.000 palabras.

**Consigna.** Pregunta en cada caso: "resume el texto en diez viñetas". Anota la longitud de la
respuesta y si se corta.

**Resultado esperado.** Con 100 palabras, el modelo se inventa material que no está. Con 10.000,
la respuesta se queda corta y empieza a perder los detalles del principio. El punto medio es el
único rango cómodo.

**Pregunta.** ¿Cómo decides tú, antes de pegar un documento, si entra entero o si lo divides?

**Idea clave.** El tamaño del texto no es un detalle: define lo que puedes esperar de la respuesta.

## D.3. Ejercicio: el formato imposible

**Material.** Un listado de veinte proveedores, cada uno con cinco campos.

**Consigna.** Pide los datos en tres formatos distintos: párrafo, lista con guiones y tabla
Markdown. Repite cada uno dos veces.

**Resultado esperado.** El formato en párrafo es el más variable entre repeticiones. La tabla es
la más estable, salvo que falte un dato. La lista intermedia.

**Pregunta.** ¿Qué formato usarías para un informe que se va a pegar en una hoja de cálculo? ¿Y
para una respuesta en un correo?

**Idea clave.** El formato no es decoración: es la diferencia entre un resultado que se puede
procesar y otro que hay que reescribir a mano.

## D.4. Ejercicio: la auditoría de instrucciones

**Material.** Un documento con diez instrucciones para una tarea que ya haces bien.

**Consigna.** Escribe esas diez instrucciones como lo harías en un chat normal, sin structurar.
Después reescríbelas con el patrón del capítulo 3. Pide al modelo que ejecute las dos versiones
sobre un caso real.

**Resultado esperado.** La versión sin estructurar necesita una o dos preguntas de aclaración y
produce un resultado que se parece a lo que ya sabías. La versión estructurada se ejecuta a la
primera.

**Pregunta.** ¿Qué parte de tu trabajo se parece más a la primera versión que a la segunda?

**Idea clave.** Lo que se sabe hacer en la cabeza se puede transferir a un modelo. La brecha está
siempre en la parte que nunca se ha escrito.

## D.5. Ejercicio: el flujo que falla en silencio

**Material.** Un archivo de datos con una columna mal nombrada.

**Consigna.** Construye un flujo mínimo: leer el archivo, extraer tres campos, devolver una tabla.
Haz que un campo no exista. Observa qué hace el sistema.

**Resultado esperado.** Sin comprobación, el modelo rellena el hueco con un valor plausible o
con una cadena vacía. Con la comprobación "si falta una columna, escribe 'formato no reconocido'
y termina", el sistema falla de forma ruidosa.

**Pregunta.** ¿Qué otros huecos de tu flujo actual podrían llenarse con una suposición?

**Idea clave.** Un flujo que falla callado es peor que uno que falla: el error se propaga
aguas abajo y alguien lo descubre tarde.

## D.6. Ejercicio: la línea roja

**Material.** Una lista de veinte tareas reales de tu trabajo.

**Consigna.** Clasifica cada tarea en dos columnas: "delega sin problema" y "nunca delego". Para
cada una de la primera columna, escribe el control que necesita. Para cada una de la segunda,
explica el motivo en una frase.

**Resultado esperado.** La columna de la derecha suele ser más corta de lo que esperabas y más
variada de lo que pensabas: no todo es "son datos confidenciales". Aparecen cosas como "el cliente
llama si oye una cosa rara", "elmoney se mueve en el momento" o "lo decide el jefe".

**Pregunta.** ¿Hay alguna tarea que durante meses has tenido en la columna de la derecha?

**Idea clave.** La lista de lo que no se delega es la política de seguridad más útil que puedes
escribir. Escribes, y por eso se cumple.

## D.7. Variante para grupos

Si el ejercicio se hace en grupo, funciona mejor con estas reglas:

1. Cada persona trae una tarea real suya. Nada inventado.
2. El grupo debate solo dos: una de la columna "delega" y una de "nunca".
3. Se escribe el control de la primera y el motivo de la segunda.
4. Al final, cada persona se lleva sus dos tareas resueltas.

El debate colectivo sobre casos reales produce decisiones que un ejercicio abstracto no produce
nunca.

## D.8. Ejercicio de transferencia: la primera semana

Si has terminado los seis ejercicios, el siguiente paso no es otro ejercicio: es aplicar uno a una
tarea real. Elige el que más tiempo te lleve cada semana y aplica el método completo:

- [ ] Escribir la tarea en una frase.
- [ ] Anotar el tiempo que lleva hoy.
- [ ] Escribir la instrucción con el patrón completo.
- [ ] Ejecutarla cinco veces y anotar el tiempo de revisión.
- [ ] Comparar el tiempo total con el de antes.
- [ ] Decidir si se queda, se ajusta o se abandona.
- [ ] Anotar la decisión y el motivo.

La casilla más importante es la última. Un piloto sin decisión escrita se convierte en una
herramienta que sigue ahí porque nadie se molestó en apagarla.

## D.9. Registro de resultados

| Fecha | Ejercicio | Qué salió mal | Qué aprendí |
| --- | --- | --- | --- |
| | | | |
| | | | |
| | | | |
| | | | |
| | | | |

Este registro es el comienzo del archivo de fuentes de tu equipo. Lo que se equivoca una vez se
suele equivocar dos veces, y lo que se aprendió una vez se olvida a las tres semanas.
