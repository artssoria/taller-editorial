Este anexo recoge las preguntas frecuentes que un lector suele tener al empezar, y las que un
equicoordinador suele tener antes de autorizar el uso de estas herramientas. Están ordenadas por
momento del proceso.

## F.1. Para quien empieza

**¿Necesito saber programar?**
No. El libro está escrito para quien usa un ordenador a diario y quiere entender lo que hace. Las
herramientas de esta guía se manejan escribiendo instrucciones, no código. El código aparece en
algunos capítulos como ejemplo de lo que ocurre por debajo, nunca como requisito.

**¿Tengo que pagar alguna suscripción?**
No para seguir el libro. Todos los capítulos se pueden hacer con el modo demostración del programa
o con herramientas gratuitas. Los capítulos 5 y 6 hablan de los proveedores de pago porque es
una decisión real de un equipo, no porque sea necesaria para aprender.

**¿Cuánto tiempo necesito?**
El libro son diez capítulos y seis laboratorios. A un ritmo cómodo de dos horas por sesión, unas
veinte horas. Los laboratorios son los que más enseñan y los que menos se saltan.

**¿Puedo usar el libro con un modelo local?**
Sí. Los capítulos 1 a 4 no dependen del proveedor. El 5 explica cómo conectar un modelo local.

**¿Sirve para mi trabajo si no trabajo con IA?**
Los capítulos 1, 2, 4 y 9 tratan de cómo funciona el procesamiento de lenguaje y de cómo se
verifica un texto. Eso sirve en cualquier trabajo con documentación, informes o clientes.

## F.2. Para quien va a introducirlo en su equipo

**¿Por dónde empiezo?**
Por una tarea. No por una política. Escribe la tarea en una frase, mide cuánto tiempo lleva y
aplica el método del capítulo 10 a ese caso. La política se escribe después, con lo aprendido.

**¿Necesito un jefe que lo aprobare?**
Si los datos que vas a usar son internos, sí. La conversación más útil no es "puedo usar una IA",
sino "esta tarea concreta, estos datos concretos, este control, este indicador". Esa conversación
se aprueba mucho más fácil.

**¿Qué hago con la resistencia del equipo?**
Primero, entenderla: casi siempre es miedo a que la herramienta reemplace a alguien o a que un
error llegue al cliente. Responder con un piloto pequeño donde la persona participa en el diseño
suele funcionar mejor que con una nota de comunicación.

**¿Y si la dirección quiere comprar la herramienta más cara?**
Perfecto. Usa el capítulo 5 para comparar el coste total y el anexo E. La pregunta útil es
"¿qué controlamos nosotros y qué no?", no "¿cuál marca compramos?".

**¿Cómo demuestro que esto funciona?**
Con un piloto de dos semanas, un indicador y un registro de cada ejecución. El informe del piloto
tiene tres líneas: qué se hizo, qué indicador salió y qué se decide.

## F.3. Preguntas incómodas

**¿Esto no va a sustituir a mi equipo?**
La respuesta honesta es que va a sustituir parte del trabajo repetitivo de las personas que lo
hacen. La parte interesante (decidir, revisar, explicar) crece. El riesgo real es otro: que el
conocimiento del proceso no quede escrito y se pierda. Por eso este libro insiste tanto en
documentar.

**¿Y si me copian un texto generado por IA en una entrega?**
Pasará. El valor de un texto profesional está menos en las frases y más en el criterio, la
precisión y la responsabilidad. La verificación es lo que convierte un texto generado en un
documento que se puede firmar.

**¿Es legal usar material de clientes con IA?**
Depende del contrato, del tipo de dato y de la política del proveedor. La respuesta honesta es
"depende", y la respuesta práctica es la misma que con cualquier tratamiento de datos: mira lo
que dice el contrato, no lo que dice la página de marketing.

**¿Qué pasa si el proveedor cambia el modelo sin avisar?**
La calidad puede cambiar de un día para otro. La prevención es la que se explica en el anexo E:
fija la versión en tu configuración y anota el modelo usado en cada ejecución.

**¿Y si meto datos confidenciales por error?**
El capítulo 8 tiene el procedimiento de los quince minutos. En resumen: revoca el acceso, copia
el registro, avisa a la persona responsable de los datos. Y después escribe la regla que faltaba,
porque volverá a pasar si no.

## F.4. Sobre el contenido de este libro

**¿Por qué hay tantos ejemplos de un taller de reparación?**
Porque el libro se escribió con un caso real a la vista. Los ejemplos concretos enseñan más que
los abstractos, y un caso concreto permite al lector comprobar si la afirmación se sostiene. Los
principios son generales; los nombres, los pedidos y las fechas son de un taller inventado para
que el lector pueda reproducirlos.

**¿Las cifras son reales?**
Las cifras de coste y tiempo del capítulo 5 y del anexo E proceden de ejercicios hechos con
material de prueba, y así se indica en cada caso. Los datos sobre herramientas y modelos cambian
con rapidez: comprueba la documentación oficial antes de tomar una decisión basada en ellos.

**¿Por qué se citan las fuentes con códigos?**
Porque el lector debe poder abrir cada fuente. Los códigos van al final del libro, con enlace y
fecha de consulta. Si un enlace deja de funcionar, el capítulo 9 explica qué hacer.

**¿Hay una versión más corta?**
Cada capítulo tiene un checklist que resume lo esencial. Con los checklists y los laboratorios se
puede trabajar sin leer el texto entero.

## F.5. Glosario rápido

| Término | Significado en una frase |
| --- | --- |
| Token | La unidad mínima de texto que procesa el modelo |
| Ventana de contexto | Todo lo que el modelo puede leer en una conversación |
| Alucinación | Una respuesta segura y falsa |
| Prompt | La instrucción que escribes |
| Plantilla | Un prompt guardado, versionado y reutilizable |
| Flujo | Un proceso con pasos fijos que usa un modelo |
| Agente | Un sistema que elige sus pasos y usa herramientas |
| Herramienta | Una función que el modelo puede invocar |
| MCP | El protocolo que conecta modelos con herramientas |
| A2A | El protocolo que conecta agentes entre sí |
| Mínimo privilegio | Dar solo los permisos que la tarea necesita |
| Credencial de contenido | Metadatos verificables sobre el origen de un archivo |
| Verificación | Comprobar que la respuesta se sostiene en una fuente |

## F.6. Glosario de los anexos y los laboratorios

| Anexo | Qué contiene |
| --- | --- |
| A | Plantillas de instrucciones listas para copiar |
| B | Checklists de seguridad y procedimiento de incidente |
| C | Registro de fuentes y método de verificación |
| D | Ejercicios adicionales de práctica |
| E | Comparación de herramientas, costes y decisión |
| F | Preguntas frecuentes y glosario rápido |
| Laboratorios 1 a 6 | Prácticas guiadas con material de trabajo |

## F.7. Si quieres continuar

1. **Lee el capítulo 8** otra vez. Es el que evita los malos momentos.
2. **Haz el laboratorio 6** y escribe el plan de 30 días de tu equipo.
3. **Escribe tu primera plantilla** con el anexo A y guárdala en un archivo.
4. **Mide una tarea** durante una semana y anota el tiempo real, no el estimado.
5. **Comparte una de tus plantillas** con otra persona. Lo que esa persona no entienda es lo que
   todavía no está escrito.
