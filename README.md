# ¿Dónde lo pone?

[English version](#where-does-it-say)

Demo: https://donde-lo-pone.vercel.app

Preguntas en castellano, catalán o inglés sobre el XIX Convenio colectivo estatal de consultoría y tecnologías de la información. La respuesta sale al margen y la frase en la que se apoya, subrayada en el texto oficial. Si no puede citar, contesta «aquí no lo pone». Las pestañas del borde permiten hojear los artículos y las tablas salariales.

Python, FastAPI, PostgreSQL y un modelo en Groq. La pantalla es HTML, CSS y JavaScript sin librerías, con modo oscuro.

![Modo claro](docs/capturas/claro.png)

![Modo oscuro](docs/capturas/oscuro.png)

## Cómo funciona

1. El modelo saca de la pregunta unas palabras en castellano.
2. PostgreSQL busca los trozos de artículos que las contienen.
3. El modelo redacta la respuesta usando solo esos trozos y copia las frases en las que se apoya.
4. El código comprueba que cada frase está en el texto. Si ninguna lo está, no se enseña la respuesta.

Las reglas están en [docs/spec.md](docs/spec.md) y las decisiones en [docs/adr](docs/adr).

## Arrancar

Hace falta Python 3.12, Docker y una [clave de Groq](https://console.groq.com/keys) en `GROQ_API_KEY`, dentro de `.env`.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d
python -m scripts.guardar
uvicorn app:app
```

Abre http://localhost:8000.

## Tests y evaluación

```
pytest
python -m scripts.evaluar
```

Con `openai/gpt-oss-120b`, las 16 preguntas salieron bien: las 11 normales citan el apartado esperado y las 5 restantes contestan «aquí no lo pone».

Los tests no llaman al modelo. `scripts/evaluar.py` sí: pasa 16 preguntas (normales, fuera de tema y con trampa) y cuenta por separado si la búsqueda encuentra el artículo y si la respuesta lo cita (o dice «aquí no lo pone» cuando toca). No juzga si la redacción es correcta. Tarda más de un cuarto de hora por los límites del plan gratuito y gasta buena parte de la cuota diaria, la misma que usa la aplicación.

## Límites

- Los sueldos salen de las tablas de 2026 y 2027 ([BOE-A-2026-9024](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-9024)). Si hay una revisión posterior, hay que volver a descargar.
- No es asesoramiento legal.
- 50 preguntas al día y unas dos por minuto, por la cuota del plan gratuito del modelo. Una pregunta repetida sale de la respuesta guardada y no cuenta.

---

# Where does it say?

Ask questions in Spanish, Catalan or English about Spain's collective agreement for IT and consulting companies. Every answer quotes the article, with the passage highlighted in the official text. If it cannot quote, it says it cannot find it.

Python, FastAPI, PostgreSQL and a model served by Groq. The front end is plain HTML, CSS and JavaScript, with a dark mode.

The model turns the question into Spanish search words, PostgreSQL full-text search finds the passages, the model writes an answer from them, and the code checks that every quote appears word for word in the source. Setup and tests are the commands above.
