import os
from typing import Literal

import httpx
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from responder import ARTICULOS, responder

load_dotenv()

PREGUNTAS_AL_DIA = 50

SUMAR_USO = """
INSERT INTO uso (dia, total) VALUES (current_date, 1)
ON CONFLICT (dia) DO UPDATE SET total = uso.total + 1
RETURNING total
"""

app = FastAPI()


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=5, max_length=300)
    idioma: Literal["es", "ca", "en"] = "es"


def sumar_uso():
    try:
        with psycopg.connect(os.environ["DATABASE_URL"]) as conexion:
            return conexion.execute(SUMAR_USO).fetchone()[0]
    except psycopg.Error as error:
        print("Error al contar la pregunta:", error)
        raise HTTPException(status_code=503)


# No consulta la base de datos para no despertarla
@app.get("/api/health")
def health():
    return {"status": "UP"}


# La pantalla lo pide entero para poder hojearlo sin más llamadas
@app.get("/api/convenio")
def convenio():
    return list(ARTICULOS.values())


@app.post("/api/preguntar")
def preguntar(datos: Pregunta):
    if sumar_uso() > PREGUNTAS_AL_DIA:
        raise HTTPException(status_code=429)
    try:
        return responder(datos.pregunta, datos.idioma)
    except (httpx.HTTPError, psycopg.Error, ValueError) as error:
        print("Error al responder:", error)
        raise HTTPException(status_code=503)


app.mount("/", StaticFiles(directory="public", html=True, check_dir=False))
