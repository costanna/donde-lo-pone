# Pregunta al convenio: reglas

Aplicación para preguntar sobre el XIX Convenio colectivo estatal de empresas de consultoría, tecnologías de la información y estudios de mercado y de la opinión pública ([BOE-A-2025-7766](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-7766)).

## Qué entra

El articulado, desde el capítulo preliminar hasta las disposiciones finales.

## Qué no entra

- Los anexos. Las tablas salariales se revisan con acuerdos posteriores y dar cifras antiguas sería peor que no dar ninguna.
- Las actualizaciones posteriores a abril de 2025. Los importes que hay dentro de los artículos (dietas, kilometraje, teletrabajo) son los de ese texto.
- Otros convenios, el Estatuto de los Trabajadores y cualquier consejo legal.

## Reglas

1. Toda respuesta lleva al menos una cita: el artículo y un fragmento copiado de él.
2. La cita tiene que salir de un artículo que la búsqueda haya recuperado para esa pregunta.
3. El fragmento tiene que aparecer literalmente en ese artículo. Solo se perdonan las diferencias de espacios, saltos de línea y mayúsculas.
4. Un fragmento de menos de 20 caracteres no vale como cita.
5. Si ninguna cita cumple las reglas 2 a 4, la respuesta es «no lo sé».
6. Si la búsqueda no encuentra ningún artículo, la respuesta es «no lo sé» y no se llama al modelo para redactar.
7. Preguntar por el importe de un sueldo devuelve «no lo sé». Esta regla depende de las instrucciones al modelo y se comprueba con `evaluar.py`, no con un test.
8. La respuesta sale en el idioma elegido (castellano, catalán o inglés). Las citas se quedan en castellano, que es el texto oficial.
9. Una pregunta tiene entre 5 y 300 caracteres.
10. Como mucho 50 preguntas al día en total, para no agotar el plan gratuito del modelo.
