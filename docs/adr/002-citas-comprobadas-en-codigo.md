# Las citas se comprueban en el código

## Contexto

Un modelo puede escribir una cita que suena bien y no está en el texto.

## Decisión

El modelo devuelve JSON con el número de la fuente y el fragmento. El código busca ese fragmento en la fuente, sin fiarse de lo que diga el modelo, y enseña el texto del convenio, no el del modelo. Si no queda ninguna cita, la respuesta es «aquí no lo pone».

## Consecuencias

Una respuesta correcta con la cita mal copiada se pierde. Se prefiere eso a enseñar una cita falsa. Esta comprobación no garantiza que la frase de respuesta interprete bien el artículo, por eso el artículo se ve al lado.
