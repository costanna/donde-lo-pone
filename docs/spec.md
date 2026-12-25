# ¿Dónde lo pone?: reglas

Aplicación para preguntar sobre el XIX Convenio colectivo estatal de empresas de consultoría, tecnologías de la información y estudios de mercado y de la opinión pública ([BOE-A-2025-7766](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-7766)).

## Qué entra

El articulado, desde el capítulo preliminar hasta las disposiciones finales, y las tablas salariales de 2026 y 2027 según su actualización ([BOE-A-2026-9024](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-9024)).

## Qué no entra

- Las tablas originales del anexo I, que quedaron sustituidas, y los anexos II y III.
- Cualquier actualización distinta de la de las tablas salariales.
- Otros convenios, el Estatuto de los Trabajadores y cualquier consejo legal.

## Reglas

1. Toda respuesta lleva al menos una cita: el artículo y un fragmento copiado de él.
2. La cita tiene que salir de un artículo que la búsqueda haya recuperado para esa pregunta.
3. El fragmento tiene que aparecer literalmente en ese artículo. Solo se perdonan las diferencias de espacios, saltos de línea y mayúsculas.
4. Un fragmento de menos de 20 caracteres no vale como cita.
5. Si ninguna cita cumple las reglas 2 a 4, la respuesta es «aquí no lo pone».
6. Si la búsqueda no encuentra ningún artículo, la respuesta es «aquí no lo pone» y no se llama al modelo para redactar.
7. Un sueldo depende del área, el grupo y el nivel. Si la pregunta no los dice, la respuesta da las opciones o explica qué falta. Esta regla se comprueba con `scripts/evaluar.py`, no con un test.
8. La respuesta sale en el idioma elegido (castellano, catalán o inglés). Las citas se quedan en castellano, que es el texto oficial.
9. Una pregunta tiene entre 5 y 300 caracteres.
10. Como mucho 50 preguntas al día en total, para no agotar el plan gratuito del modelo.
11. Una respuesta encontrada se reutiliza durante 7 días, sin pasar del cambio de año, para la misma pregunta e idioma. No llama al modelo ni cuenta para el cupo. De la pregunta solo se guarda un resumen (hash).
