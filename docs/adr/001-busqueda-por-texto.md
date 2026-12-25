# Búsqueda por texto de PostgreSQL en lugar de embeddings

## Contexto

Hay que encontrar, entre 57 artículos, los que contestan una pregunta escrita en lenguaje normal y en tres idiomas. El convenio está en castellano.

## Decisión

Antes de buscar, el modelo convierte la pregunta en unas pocas palabras en castellano. Con ellas se busca en PostgreSQL con la configuración `spanish`, que ya trata plurales y conjugaciones. Los artículos largos se parten en trozos de unos 2500 caracteres.

## Consecuencias

No hace falta un proveedor de embeddings ni una base de datos vectorial. A cambio, cada pregunta gasta dos llamadas al modelo, y si las palabras elegidas no aparecen en el artículo, la búsqueda no lo encuentra. `scripts/evaluar.py` mide la búsqueda por separado para ver cuándo pasa.
