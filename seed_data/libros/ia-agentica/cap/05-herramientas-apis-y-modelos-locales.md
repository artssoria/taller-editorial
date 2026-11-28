# Herramientas, APIs y modelos locales

## Objetivos

- Distinguir interfaz de chat, API y modelo local, y saber cuándo usar cada una.
- Guardar credenciales de forma segura en tu equipo.
- Elegir proveedor y modelo según el tipo de tarea y el nivel de sensibilidad.
- Medir el coste y el tiempo de una tarea repetitiva con IA.

## En palabras simples

Hay tres formas de poner un modelo de lenguaje a trabajar, y se parecen a tres formas de contratar a alguien:

1. **Interfaz de chat**: como pedirle advice a un compañero que está a un clic. Cuesta cero
instalación, es fácil de probar y **no se automatiza bien**.
2. **API**: como contratar a un proveedor con un contrato. Pagas por uso, lo automatizas todo y
puedes integrarlo con tus sistemas, pero necesitas programarlo (o usar una herramienta que lo haga por ti) y **guardar una clave de acceso**.
3. **Modelo local**: como tener a la persona en tu propia oficina. No sale nada de tu red y puedes
usarlo sin límite, pero necesitas un equipo potente y saber administrarlo.

La analogía del coste ayuda. En el chat pagas con tu tiempo: cada tarea la haces a mano. En la API pagas con dinero: cada tarea se automatiza. En local pagas con hardware y mantenimiento.

## Cómo funciona

### Las tres capas de cualquier integración

Cuando tu programa llama a un modelo, hay siempre tres capas, y conviene saber en cuál falla:

```
tu aplicación  →  cliente HTTP (endpoint + clave)  →  modelo (tokens, temperatura)
```

Errores típicos:

| Capa | Síntoma | Causa habitual |
| --- | --- | --- |
| Tu aplicación | "Variable no definida" | Error de código o de parámetros |
| Cliente HTTP | 401 / 403 | Clave ausente, caducada o sin permisos |
| Cliente HTTP | 429 | Límite de peticiones alcanzado |
| Modelo | Respuesta vacía o incoherente | Entrada ambigua, contexto lleno o filtro de seguridad |

Reconocer la capa ahorra mucho tiempo: si te da 401, el problema **nunca** es el prompt.

### Guardar las claves sin exponerlas

Reglas prácticas, en orden de preferencia:

1. **Variable de entorno**: la clave no está en ningún archivo. Es lo más simple y lo más seguro
para uso personal.
2. **Archivo de configuración local** con permisos solo para tu usuario (permisos 600), fuera del
repositorio Git y añadirlo siempre a `.gitignore`.
3. **Gestor de secretos del sistema** (llavero del sistema operativo, gestor de secretos del
servidor). Lo ideal en equipos.

Reglas de higiene, siempre:

- **Nunca** pegues una clave en un chat, en un correo o en un documento compartido.
- **Nunca** la escribas en el código: léela de una variable o de un archivo ignorado por Git.
- Si una clave se ha filtrado, **revócala y genera otra**: limpiar el chat no es suficiente.
- Usa una clave distinta por proyecto, para poder revocar solo una.

### Elegir proveedor: criterios, no marcas

| Criterio | Pregunta que te haces |
| --- | --- |
| Sensibilidad de los datos | ¿Pueden salir de mi organización? Si no, modelo local o proveedor con contrato claro |
| Volumen | ¿Cuántas llamadas al mes y de qué tamaño? Eso define el presupuesto |
| Formato de salida | ¿Necesitas JSON estricto, datos estructurados o texto libre? |
| Herramientas | ¿Necesita leer archivos, buscar en la web o ejecutar acciones? |
| Estabilidad | ¿Qué pasa si el proveedor cambia el modelo o sube el precio? |
| Latencia | ¿La respuesta tiene que ser inmediata o puede esperar? |

Un patrón recomendado para no depender de un único proveedor: **separa el prompt del modelo**. Guarda tus instrucciones en archivos (como en el capítulo 4) y elige el modelo en el momento de ejecutar. Así cambiar de proveedor es cambiar un parámetro, no reescribir el trabajo.

## En la práctica

### Prueba comparativa de tres proveedores con la misma tarea

1. **Elige una tarea real** con una salida verificable: por ejemplo, extraer de 20 correos el
nombre, la fecha y el número de pedido, y devolver una tabla.
2. **Escribe el prompt una sola vez** y guárdalo en `plantillas/`.
3. **Ejecuta en tres proveedores** (o dos locales y uno en la nube) con el mismo prompt.
4. **Mide cuatro cosas**:

| Métrica | Cómo se mide |
| --- | --- |
| Exactitud | Campos correctos / campos totales, revisados a mano |
| Formato | ¿Cumplió el formato pedido sin correcciones? |
| Coste | Tokens usados × precio del proveedor |
| Tiempo | Tiempo total, incluido el esperar |

5. **Anota los fallos por tipo**: datos inventados, formato roto, campos omitidos, negatividad.
6. **Decide con los datos**: qué proveedor usas para qué tipo de tarea.

### Instalación de un modelo local (esquema)

Si tienes un equipo con GPU o Apple Silicon con suficiente memoria, puedes usar un servidor local:

1. Descarga el gestor (por ejemplo, una aplicación tipo Ollama).
2. Descarga un modelomoderate (7B o 14B son puntos de partida razonables para equipos de usuario).
3. Levanta el servidor y comprueba que responde a una pregunta sencilla.
4. **Apunta el endpoint**: los servidores locales suelen exponer una API compatible con el formato
de los proveedores de nube, de modo que puedes cambiar la URL base y la clave (que allí puede ser cualquier texto).
5. Prueba tus plantillas reales y mide calidad frente a la nube.

Criterio práctico: un modelo local de 7B–14B parámetros resuelve bien resúmenes, clasificación y redacción; para razonamiento complejo o código delicado, la nube sigue ganando.

### Política de uso de credenciales para un equipo pequeño

Escribe un archivo `POLITICA-CLAVES.md` con cinco líneas:

- Dónde se guardan las claves (ruta y permisos), nunca el valor.
- Quién puede crear y revocar claves.
- Qué rotación se hace (por ejemplo, cada seis meses o cuando alguien sale).
- Cómo se reporta una filtración (a quién y en cuánto tiempo).
- Qué cuentas personales están prohibidas para datos de trabajo.

## Errores frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| Error 401 o 403 | Clave incorrecta, caducada o sin permisos | Revisa la clave y el alcance; no es el prompt |
| Error 429 | Demasiadas peticiones o cuota | Aplica espera progresiva y reduce frecuencia |
| Coste inesperado | Se envían tokens de entrada enormes en cada llamada | Guarda el contexto en caché o resume antes de enviar |
| El modelo local "no sabe" | Tamaño del modelo insuficiente para la tarea | Usa un modelo mayor o la nube para esa tarea |
| La clave terminó en Git | Falta el `.gitignore` | Revoca la clave, limpia el historial y añade la regla |
| Resultados distintos entre proveedores | Prompt optimizado para uno | Normaliza el prompt: formato explícito y ejemplos |

## Si algo sale mal

**Si una clave se ha filtrado:** revócala en el panel del proveedor en el mismo momento, genera
otra, actualiza tu configuración y revisa el historial del repositorio para eliminar la versión antigua. Anota la fecha y la causa: es el dato que sirve para que no se repita.

**Si la calidad cae de golpe:** comprueba primero si cambió el modelo por defecto del proveedor. Los
proveedores actualizan sus modelos sin avisar y eso altera el comportamiento. Fijar la versión del modelo en la configuración es la medida que evita sorpresas.

**Si el coste se dispara:** mira primero el tamaño de las entradas. Repetir un contexto largo en
cada llamada multiplica el gasto; resumir o recuperar solo lo relevante suele resolverlo.

## Casos resueltos

### Caso 1: Tres proveedores, una misma tarea

**Tarea de prueba.** Clasificar 50 correos en cuatro categorías (factura, aviso, reclamación,
otro) y devolver una tabla con categoría y resumen de dos líneas.

| Proveedor | Aciertos | Formato correcto | Coste por lote | Notas |
| --- | --- | --- | --- | --- |
| Proveedor A (nube, modelo grande) | 47/50 | Sí | 0,60 € | Résumé largo en dos casos |
| Proveedor B (nube, modelo pequeño) | 44/50 | Sí | 0,20 € | Confundió dos facturas con avisos |
| Modelo local (7B) | 41/50 | No, hay que corregirlo | 0 € | Formato inconsistente |

**Decisión.** Se usa el proveedor B para el trabajo diario y el A solo para los lotes que fallan. El
modelo local se queda para la clasificación interna que no contiene datos de clientes.

El dato que sorprendió a todos fue el tiempo de revisión. Con el proveedor A, Rosa vio que su tiempo se reducía. Pero la revisión de los tres casos dudosos llevaba más rato. La comparación debe hacerse con el tiempo total, no solo con el precio.
Rosa vio que su tiempo se reducía, pero la revisión de los tres casos dudosos llevaba más rato. La comparación debe hacerse con el tiempo total, no solo con el precio.

### Caso 2: "La clave terminó en el repositorio"

**Situación.** Alguien pegó la clave de un proveedor en un archivo de configuración y lo subió al
repositorio del equipo.

**Pasos.**

1. Se revoca la clave en el panel del proveedor y se genera otra.
2. Se actualiza la configuración local del equipo.
3. Se busca la clave en el historial del repositorio y se limpia con una herramienta de reescritura
de historial.
4. Se añade el archivo al `.gitignore` y se documenta en `POLITICA-CLAVES.md` que las claves viven
en variables de entorno.
5. Se escribe en el informe del incidente: la causa fue "comodidad durante una instalación rápida".

**Lo que se aprendió.** La limpieza del historial no es opcional: mientras la clave siga en el
historial, cualquiera que clone el repositorio la tiene. Y revocar la clave es lo primero: es la acción que reduce el daño, y no depende de nadie más.

### Caso 3: Un modelo local en un equipo modesto

**Situación.** Un negocio de cuatro personas quiere procesar invoices con IA sin enviar datos de
clientes a internet.

**Solución aplicada.**

1. Se instaló un gestor de modelos locales en un equipo con 16 GB de memoria.
2. Se descargó un modelo de tamaño medio y se probó con los cinco casos reales del capítulo.
3. Se comparó con la nube en la misma tarea: el modelo local acertó en 9 de 10 y falló en el
formato, que se corrigió con una instrucción más estricta.
4. Se dejó el modelo local para las tareas internas y la nube para las que necesitan más calidad,
con datos anonimizados.

**Lo que se aprendió.** El argumento del modelo local no suele ser "es mejor", sino "los datos no se
mueven". Eso es un requisito, no una preferencia, y se cumple desde el primer día aunque la calidad sea algo menor.

## Preguntas frecuentes del lector

**¿Cuánto cuesta realmente una tarea con IA?**
Suma tres cosas: el precio de la API, el tiempo de revisión humana y el coste de corregir los errores. En muchas tareas el segundo término domina. Mide el tiempo de revisión desde el primer día.

**¿Qué pasa si el proveedor cambia el modelo por defecto?**
La calidad puede cambiar de un día para otro. La respuesta preventiva es sencilla: fija la versión del modelo en tu configuración y anota en el registro qué modelo usaste en cada ejecución.

**¿Se puede usar la IA desde el móvil?**
Sí, para tareas cortas. Para flujos con datos de clientes, mejor desde el equipo, donde tienes las plantillas, el registro y las credenciales bien ordenados.

**¿Vale la pena instalar un modelo local en un equipo pequeño?**
Depende del volumen y de la sensibilidad. Con muchos documentos confidentiales y un volumen bajo, puede no compensar. Con volumen alto, suele compensar: el coste por tarea baja mucho.

## Para profundizar

- Anota en una tabla el coste real (dinero más tiempo) de las tres tareas de IA que más usas.
- Revisa qué claves de tu equipo están guardadas en archivos y pásalas a variables de entorno.
- Continúa con el capítulo 6: cuando la tarea necesita leer información y actuar sobre ella, ya no
hablamos de prompts, sino de agentes.

## Checklist

- [ ] Sé distinguir chat, API y modelo local y cuándo usar cada uno.
- [ ] Mis claves están en variable de entorno o en archivo con permisos 600, ignorado por Git.
- [ ] Cada proyecto tiene su propia clave y sé cómo revocarla.
- [ ] He medido exactitud, formato, coste y tiempo al comparar proveedores.
- [ ] Mis prompts están separados del modelo para poder cambiar de proveedor.
- [ ] Tengo una política escrita de uso de credenciales.

## Práctica

**Comparar tres proveedores con la misma tarea (60 minutos)**

1. Elige una tarea de tu trabajo con resultado verificable (extraer campos, clasificar correos,
resumir un texto).
2. Escribe el prompt maestro y guárdalo con el patrón del capítulo 3.
3. Ejecuta en tres proveedores (si solo tienes uno, compara dos modelos del mismo proveedor).
4. Revisa a mano 20 resultados y cuenta los errores por tipo.
5. Calcula el coste estimado por ejecución y extrapola a un mes.
6. Escribe la decisión: qué proveedor usarías para esa tarea y por qué, en tres líneas.

**Resultado esperado:** una tabla comparativa y una decisión escrita. Si no puedes costear la
llamada, calcula al menos las horas que te ahorra y compáralas con el precio de tu tiempo.

## Mini-test

1. ¿En qué se diferencian una interfaz de chat, una API y un modelo local?
2. ¿Por qué una clave nunca debe escribirse en el código?
3. ¿Qué error HTTP indica que el problema es la clave y no el prompt?
4. ¿Qué cuatro métricas comparas al elegir proveedor?
5. ¿Por qué conviene guardar los prompts separados del modelo?

### Soluciones

1. El chat es manual y sin instalación; la API se automatiza, se paga por uso y necesita clave;
el modelo local se ejecuta en tu propio equipo, sin envío de datos, pero exige hardware.
2. Porque el código se comparte, se versiona y a veces se filtra; la clave debe vivir fuera del
repositorio y poder revocarse de forma independiente.
3. El 401 (no autorizado) o el 403 (prohibido). El 429, en cambio, significa límite de peticiones.
4. Exactitud, cumplimiento del formato, coste y tiempo.
5. Porque así cambiar de proveedor o de modelo es cambiar un parámetro, no reescribir todo el
material ya validado.
