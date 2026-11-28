# Laboratorio 2: kit de prompts y biblioteca de plantillas

## Objetivo

Construir tu biblioteca personal de instrucciones reutilizables y comprobadas.

## Materiales

- Un archivo `plantillas.md` (o una carpeta `plantillas/`).
- Acceso a un modelo de lenguaje (el de demostración del taller sirve).
- Cinco tareas reales de tu trabajo.

## Pasos

1. Escribe cinco tareas que repitas cada semana. Para cada una anota: entrada, resultado esperado y
   criterio de calidad.
2. Redacta la instrucción de cada tarea con el patrón completo: rol, contexto, tarea, formato,
   límites y criterio de calidad.
3. Prueba cada plantilla al menos dos veces y anota los fallos.
4. Convierte cada fallo repetido en una regla fija dentro de la plantilla.
5. Nombra cada plantilla con una acción y un contexto: `extraer-datos-factura.md`,
   `redactar-respuesta-reclamacion.md`.
6. Añade a cada archivo: fecha de última revisión, modelo con el que la probaste y las fuentes de
   datos que necesita.

## Resultado esperado

Cinco plantillas probadas, con fecha y modelo, y una nota del tipo: "esta plantilla falla cuando el
correo no lleva número de pedido; por eso pide que lo busque en el asunto y, si no lo encuentra,
que responda con un mensaje de aviso".

## Criterios de corrección

- Las cinco plantillas tienen los seis elementos del patrón.
- Cada una incluye una salida legítima para el caso de "falta información".
- Cada una está fechada y anotada con el modelo probado.
- Al menos una plantilla se ha modificado después de detectar un fallo repetido.
