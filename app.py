from typing import Literal

import httpx
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from base_datos import conectar
from cache import guardar_respuesta, leer_respuesta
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
        with conectar() as conexion:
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
    # Una respuesta ya dada no llama al modelo ni cuenta para el cupo
    guardada = leer_respuesta(datos.pregunta, datos.idioma)
    if guardada is not None:
        return guardada
    if sumar_uso() > PREGUNTAS_AL_DIA:
        raise HTTPException(status_code=429)
    try:
        resultado = responder(datos.pregunta, datos.idioma)
    except (httpx.HTTPError, psycopg.Error, ValueError) as error:
        print("Error al responder:", error)
        raise HTTPException(status_code=503)

    # Un "no lo pone" no se guarda: a veces es un fallo pasajero del modelo
    if resultado["encontrada"]:
        guardar_respuesta(datos.pregunta, datos.idioma, resultado)
    return resultado


app.mount("/", StaticFiles(directory="public", html=True, check_dir=False))
