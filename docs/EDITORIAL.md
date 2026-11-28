# Método editorial

Este documento explica el estilo del libro piloto y el método que hay que seguir para
escribir otro con el mismo nivel de calidad. Es la parte del proyecto que no se puede
comprobar con un test: depende de criterio.

---

## 1. Para quién se escribe

El libro piloto está escrito para **personas que trabajan con una herramienta digital y
tienen dificultades con la lectura larga y técnica**. No es un manual para especialistas ni
un tutorial para principiantes absolutos.

Las tres consecuencias que de ahí se derivan:

1. **Una idea por sección.** Cada apartado explica una cosa. Si un apartado necesita dos
   títulos, son dos apartados.
2. **Frases cortas.** Se mide con el índice de Fernández Huerta sobre la prosa. El
   programa avisa cuando pasa de 90.
3. **Ejemplos concretos y reproducibles.** Un ejemplo que el lector puede repetir con los
   mismos datos enseña más que una explicación abstracta.

---

## 2. La estructura de un capítulo

Los bloques pedagógicos no son un adorno: son el orden en que un lector con poco tiempo
consigue el máximo.

| Bloque | Longitud de referencia | Qué hace |
| --- | --- | --- |
| Objetivos | 3-5 viñetas | Convierte el capítulo en una promesa verificable |
| En palabras simples | 150-250 palabras | Da la idea central sin tecnicismos |
| Cómo funciona | 400-700 palabras | Explica el mecanismo con detalle |
| En la práctica | 400-700 palabras | El procedimiento paso a paso |
| Errores frecuentes | 3-5 entradas | Lo que suele salir mal y por qué |
| Si algo sale mal | 3-5 entradas | Qué hacer cuando algo falla |
| Casos resueltos | 2-3 casos | El mismo concepto en otro contexto |
| Preguntas frecuentes | 4-6 preguntas | Las dudas reales del lector |
| Checklist | 5-8 puntos | Lo que hay que recordar |
| Práctica | Un ejercicio | Algo que el lector hace |
| Mini-test | 5-8 preguntas | Comprobación de lo aprendido |
| Soluciones | Las respuestas | Con una explicación breve |

El orden importa: la gente que solo tiene dos minutos lee *En palabras simples* y el
*Checklist*, y debe salir con algo útil.

---

## 3. Reglas de escritura

### Título del capítulo

- En minúsculas las palabras cortas, en mayúsculas las largas. *"Cómo funciona un modelo
  de lenguaje sin matemáticas"*.
- Sin punto final.
- Sin numeración: el número lo pone el maquetador.

### Subtítulos (apartados de nivel 2)

- Nombre del bloque pedagógico, con mayúscula inicial: *"En palabras simples"*.
- Sin artículos: *"Errores frecuentes"*, no *"Los errores frecuentes"*.

### Párrafos

- Primera frase: la idea. Segunda frase: el matiz. Tercera frase: el ejemplo.
- Entre 12 y 25 palabras por frase. Por encima de 32, el programa avisa.
- Dos espacios después de un punto. Sí, en un texto en español es más legible.

### Palabras

| En lugar de | Escribe |
| --- | --- |
| utilizar | usar |
| realizar | hacer |
| implementar | poner en marcha |
| hacer clic | pulsar |
| acceder a | entrar en |
| No.ob | no |

Se pueden usar palabras técnicas, pero la primera vez hay que explicarlas: *"Un
autenticador-resistant al phishing (una llave física que solo funciona en el sitio
correcto)"*.

### Números y unidades

- Separador de millares con punto: `1.500`.
- Decimal con coma: `2,7`.
- Espacio entre el número y la unidad: `20 %`, `4 min`.
- Fechas en formato largo: `14 de febrero`.

### Citas

El formato es `[S-001]`, pegado a la frase que apoya. Se pueden combinar: `[S-004] [S-005]`.

Reglas:

- Solo se cita lo que se ha abierto y leído.
- No se cita para afirmaciones que no lo necesitan (*"un buen prompt es corto"*).
- No se citan dos fuentes si solo una apoya la frase.
- Cuando hay una fuente general (*"la normativa dice que"*) se busca la fuente concreta o
  se reescribe la frase sin pretensión de autoridad.

---

## 4. El registro de fuentes

Cada fuente tiene: código, título, editor, fecha de publicación, URL, fecha de consulta,
tipo y para qué se usa en el libro.

```
S-004 | OWASP GenAI Security Project (Top 10 for LLM and Agentic Applications)
      | editor: OWASP Foundation | publicado: 2025 | consultado: 2026-01-01
      | url: https://genai.owasp.org/ | tipo: guía técnica
      | uso: capítulos 6 y 8
```

El campo `uso` es el que evita que el registro crezca sin criterio: obliga a justificar por
qué está cada fuente.

El ID no se recicla. Si una fuente deja de estar disponible, se marca como retirada y se
conserva el registro.

---

## 5. El método de verificación

El libro piloto pasó por este circuito, capítulo a capítulo.

### Paso 1. Extraer las afirmaciones verificables

Se listan las afirmaciones que alguien con acceso a la fuente podría comprobar. No se
cuentan las opiniones, las definiciones del autor ni las instrucciones.

### Paso 2. Contrastar con la fuente

Cada afirmación se clasifica:

| Resultado | Qué se hace |
| --- | --- |
| Respaldada | Se deja |
| Parcial | Se reescribe la frase para que encaje con lo que la fuente sí dice |
| Sin respaldo | Se elimina o se sustituye por una frase que remite al documento sin afirmar datos concretos |

### Paso 3. Comprobar las citas

El validador automático comprueba que todos los códigos citados existen. Es una
comprobación mecánica: no sustituye a la lectura, pero atrapa los errores que se cuelan
al reescribir.

### Paso 4. Revisión editorial

Una persona lee buscando tres cosas:

- frases que suenan más seguras de lo que son;
- afirmaciones sobre el futuro ("esto cambiará en dos años");
- zonas donde el texto promete más de lo que entrega.

### Paso 5. Comprobar el texto corrupto

```bash
python3 tools/lint_texto.py seed_data/libros/ia-agentica
```

Los modelos que no respetan el idioma devuelven mezclas que pasan desapercibidas. Esta
comprobación las caza.

---

## 6. Lo que hace que un capítulo funcione

### Los ejemplos tienen nombre

"*El modelo devuelve un correo con el número de pedido P-1024*" se recuerda; "*el modelo
devuelve un correo con los datos correctos*" no. Los ejemplos del libro usan un taller de
reparación inventado, con los mismos datos en todos los capítulos, para que el lector
pueda comparar y repetir.

### Los errores son concretos

No *"a veces da errores"*, sino *"el campo `estado` pasó a llamarse `estado_actual` y el
flujo seguía buscando `estado`: la herramienta devolvía un campo vacío y el modelo lo
rellenaba con su suposición"*.

### Lo difícil se dice

La parte más útil de un libro técnico es la que el autor tuvo que trabajar para
entender. Si un apartado se puede resumir en dos líneas, no debería estar ahí.

---

## 7. Errores que se han cometido en este proyecto

Se dejan escritos porque son los que más tiempo han costado.

| Error | Cómo se detectó | Cómo se corrigió |
| --- | --- | --- |
| Los capítulos del PDF no tenían título | El verificador de PDF no encontraba el título en la página que decía el índice | El maquetador compone el título del capítulo |
| El índice apuntaba una página antes de la real | El mismo verificador | La página del encabezado se anota después de dibujarlo, porque puede saltar de página |
| El texto justificado no llegaba al margen | Lectura del PDF | El hueco natural entre palabras se sumaba al sobrante repartido |
| Aparecían ideogramas en medio de frases | A ojo, al releer | Se escribió el detector de texto corrupto (`taller/textlint.py`) |
| El presupuesto de páginas decía 86 y el PDF tenía 97 | Comparando el informe con el archivo | El estimador cuenta capítulos, laboratorios, anexos y glosario, con 380 palabras por página |
| Se podía exportar un libro sin revisar ni aprobar | Auditoría funcional del programa | La exportación comprueba la validación y las aprobaciones antes de escribir nada |
| El estado de un capítulo estaba en dos sitios y se contradecía | Auditoría funcional del programa | El estado vive en la cabecera del capítulo; `estado.json` guarda el historial |
| Una cita `[s-001]` en minúsculas no se detectaba como huérfana | Auditoría funcional del programa | El código se normaliza antes de compararlo con el registro |
| Palabras en inglés dentro de la prosa (`almosto`, `limitations`) | El detector de texto corrupto, ampliado a las tablas | Se corrigieron a mano y el detector avisa de esas formas |
| Una flecha `→` salía como `?` en el PDF | La comprobación de caracteres representables | Las flechas se traducen a `->`; el resto de símbolos avisa antes de exportar |
| Un párrafo duplicado y corrupto en el capítulo 3 | Lectura seguida del detector | Se borró; el detector no lo habría visto (era español) |

La lección: **cada defecto encontrado se convierte en una comprobación automática**. Es la
forma de que no vuelva a pasar en el siguiente libro.

---

## 8. Checklist antes de publicar

- [ ] Todos los capítulos están aprobados.
- [ ] La validación no tiene errores.
- [ ] Los avisos se han revisado uno a uno (o se ha escrito por qué se aceptan).
- [ ] No queda ningún `[PENDIENTE]` (salvo menciones que hablen del marcador).
- [ ] Todas las citas apuntan a una fuente del registro.
- [ ] El registro de fuentes tiene URL y fecha de consulta en todas las entradas.
- [ ] `tools/lint_texto.py` no devuelve errores.
- [ ] `tools/verificar_pdf.py` devuelve OK.
- [ ] El PDF se ha abierto y se ha leído al menos la portada, el índice y un capítulo.
- [ ] El EPUB se ha abierto en un lector de ebooks.
- [ ] El HTML se ha abierto en el navegador, con el índice y los enlaces a los capítulos.
- [ ] El número de páginas está dentro del objetivo.
- [ ] Los capítulos están en orden y ninguno se ha quedado sin revisar.
