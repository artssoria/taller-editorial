Este anexo traduce el capítulo 5 a una decisión concreta: qué herramienta usar para cada tipo de
tarea. No es un catálogo de productos, porque eso caduca. Es un procedimiento de comparación que
puedes repetir cuando el mercado cambie, que es cada pocos meses.

## E.1. Las cuatro familias de herramientas

| Familia | Qué es | Ejemplo de uso | Riesgo principal |
| --- | --- | --- | --- |
| Chat | Ventana de conversación con un modelo | Redactar, resumir, explicar | Se pega material sensible |
| API | Interfaz para llamar al modelo desde un programa | Flujos repetidos, integración | Claves y costes desatendidos |
| Modelo local | El modelo se ejecuta en tu equipo | Datos que no pueden salir | Recursos y mantenimiento |
| Herramienta de flujo | Programa que encadena pasos con modelos | Procesos con control y registro | Propietario sin export |

La primera pregunta de cualquier decisión es de qué familia es la opción que estás considerando.

## E.2. La comparación con cinco casos reales

Antes de decidir, reune cinco casos reales de tu trabajo. No cinco ejemplos inventados: cinco
cosas que tuvieras que hacer la semana pasada.

| Caso | Qué necesita el modelo | Cómo lo sabe |
| --- | --- | --- |
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

Para cada caso, anota cuatro columnas:

| Caso | ¿El resultado es verificable? | ¿El error es caro? | ¿Cuánto se repite? | ¿Qué datos entran? |
| --- | --- | --- | --- | --- |
| 1 | sí / no | bajo / medio / alto | diario / semanal / puntual | públicos / internos / confidenciales |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

### La lectura de la tabla

- **Verificable + error barato + frecuente** = candidato ideal a automatizar. Empieza aquí.
- **Verificable + error caro** = automatiza solo la preparación, no la decisión.
- **No verificable** = la persona tiene que mirar igual. La IA puede acelerar el borrador, pero
  el trabajo de fondo sigue ahí.
- **Error caro o datos confidenciales** = caso de lectura, no de ejecución. El modelo ayuda a
  pensar; no actúa.

## E.3. Contar el coste real

El precio de la API es solo una parte. El coste total de una tarea tiene cuatro componentes:

```
Coste total = precio de la API
             + tiempo de revisión humana
             + tiempo de corrección de errores
             + coste de mantenimiento
```

Ejemplo real, con cifras redondeadas de un ejercicio del libro:

| Componente | Herramienta A | Herramienta B |
| --- | --- | --- |
| API (50 lotes al mes) | 30,00 € | 10,00 € |
| Revisión (2 min por lote) | 3,25 h | 3,25 h |
| Correcciones (3 frente a 1) | 4,50 h | 1,50 h |
| Mantenimiento | 1 h/mes | 1 h/mes |
| **Total mensual** | **39,75 h + 30 €** | **15,75 h + 10 €** |

La herramienta más cara en la factura es la más barata en tiempo. Por eso el piloto tiene que
medir el tiempo de revisión desde el primer día, no al final.

## E.4. Decidir entre nube y modelo local

| Pregunta | Si la respuesta es sí | Si la respuesta es no |
| --- | --- | --- |
| ¿Los datos no pueden salir de la organización? | Modelo local | Nube aceptable |
| ¿El volumen es de cientos de tareas al mes? | Nube | Local |
| ¿Nadie tiene tiempo para mantener un modelo? | Nube | Local |
| ¿El equipo tiene un equipo con 16 GB o más? | Local posible | Nube |
| ¿Necesitas la mejor calidad disponible? | Nube | Local aceptable |

La respuesta typical es "nube con datos anonimizados, y local para lo que no sale". Es la que
recomienda este libro, no por ser moderna, sino porque es la que se puede sostener.

## E.5. El coste de un modelo local

No es cero. Estas son las partidas que se olvidan:

| Partida | Estimación |
| --- | --- |
| Equipo con memoria suficiente | 800 € a 2.500 € |
| Instalación y configuración | 8 a 16 horas la primera vez |
| Descarga del modelo | 5 a 20 GB según el tamaño |
| Mantenimiento | 2 horas al mes |
| Tiempo de respuesta | Entre 3 y 30 segundos por tarea |
| Calidad | Entre un 60 % y un 95 % de la nube según la tarea |

Si la tarea genera cien ejecuciones al mes, el tiempo de espera acumulado es de 25 a 50 minutos
diarios. En una tarea interactiva, eso lo cambia todo; en un proceso por lotes, no.

## E.6. El coste de las API que se olvidan

- Claves de API en repositorios, con historial que no se limpia.
- Facturas que crecen porque un proceso de prueba se quedó ejecutándose.
- Peticiones repetidas por un error de reintento mal configurado.
- Datos de más: un contexto diez veces más largo que el necesario multiplica el coste.

Un control simple que evita el 90 % de los casos: un registro de uso y una alerta de gasto
mensual. Y la regla de que las claves viven en variables de entorno, nunca en un archivo del
proyecto.

## E.7. Hoja de decisión: ¿proyecto o servicio?

| Situación | Recomendación |
| --- | --- |
| Tarea única, sin repetición | Chat. No construyas nada |
| Tarea repetida, salida revisada | Flujo con API y plantilla versionada |
| Tarea repetida, con acciones externas | Flujo con registro y aprobación por lote |
| Datos que no pueden salir | Modelo local |
| Proceso crítico del negocio | Software con personas dentro, no un sistema agente |

La última fila es la más importante y la que más se olvida. Un proceso crítico no se resuelve con
una herramienta de IA: se resuelve escribiendo el proceso, y la IA entra como apoyo.

## E.8. Cómo hacer el piloto de una herramienta

1. **Una tarea.** Solo una.
2. **Dos semanas.** Suficiente para ver dos ciclos completos.
3. **Una persona.** Que sea la que la usará.
4. **Un indicador.** Tiempo total por tarea, o porcentaje de acierto.
5. **Registro de cada ejecución.** Sin registro no hay evaluación.
6. **Una reunión de cierre.** Con la decisión escrita.

### La pregunta de cierre

"¿Cuánto tiempo he ahorrado y cuántos errores he tenido?"

Si la respuesta es "un montón de tiempo y ningún error", hay que suspectar del proceso: casi
nadie tiene cero errores. Anota el tiempo de revisión, que es el que suele esconder el coste real.

## E.9. Lista de comprobación para cambiar de herramienta

Cuando cambies de proveedor o de modelo, recorre esta lista. Cambiar de herramienta sin hacer
este recorrido es la causa habitual de la degradación silenciosa.

- [ ] ¿Qué tareas estaban en marcha? Lista, no impresión.
- [ ] ¿Se ha ejecutado la sesión de pruebas completa con el modelo nuevo?
- [ ] ¿El formato de salida sigue igual? Comparar dos ejecuciones.
- [ ] ¿Han cambiado las cifras de referencia del modelo? No uses las del modelo anterior.
- [ ] ¿Se ha actualizado la versión en la configuración del equipo?
- [ ] ¿Se ha anotado en el registro de ejecuciones el cambio de modelo?
- [ ] ¿Se ha avisado a quien revisa los resultados?

## E.10. Qué anotar en cada cambio

```
2026-02-20 | proveedor: X | modelo: Y (antes: Z) | tareas afectadas: resumen, informes |
motivo: fin del modelo anterior | resultado de las pruebas: 18/20 correctas |
revisión: se ajustaron 2 plantillas | responsable: Rosa
```

Un cambio de modelo sin registro es un cambio sin memoria. Cuando algo empeore dos meses después,
este registro dice en qué momento empezó.
