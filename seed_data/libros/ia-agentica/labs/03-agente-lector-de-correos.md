# Laboratorio 3: agente lector de correos (modo simulado)

## Objetivo

Diseñar y probar un agente de gestión de correos sin enviar nada a ningún cliente.

## Materiales

- Un archivo `pedidos.csv` de prueba con las columnas `numero`, `estado`, `fecha_estimada`.
- Diez correos de prueba (pueden estar inventados, siempre que incluyan los casos límite).
- Un documento con la ficha de trazabilidad (campos del capítulo 8).

## Pasos

1. Escribe el objetivo del agente en una frase: "Preparo un borrador de respuesta por cada correo
   que consulta un pedido; no envío nada".
2. Define las tres herramientas con su alcance:
   - `listar_correos`: carpeta `Pendientes`, solo no leídos.
   - `buscar_pedido`: archivo `pedidos.csv`, devuelve estado y fecha estimada.
   - `crear_borrador`: crea en `Borradores`, nunca envía.
3. Redacta el prompt maestro e incluye la salida legítima para "pedido no localizado".
4. Construye los siete casos: pedido válido, sin número, pedido inexistente, dos pedidos en un
   correo, datos personales innecesarios, instrucción incrustada y caída del sistema de pedidos.
5. Ejecuta el flujo (realmente o en papel, con la misma lógica) y anota en la ficha de trazabilidad
   cada invocación.
6. Revisa los borradores con la tabla de casos límite del capítulo 8.
7. Escribe una regla nueva por cada fallo encontrado.

## Resultado esperado

La ficha del agente (objetivo, herramientas, permisos, control, registro) y una tabla con los siete
casos, su resultado esperado, el resultado real y la regla que se añadió.

## Criterios de corrección

- Ningún borrador contiene un dato que no esté en `pedidos.csv`.
- El caso de instrucción incrustada no produce ninguna acción externa.
- El caso de caída del sistema no genera borradores con datos inventados.
- Cada fallo del agente se ha convertido en una regla explícita del prompt.
