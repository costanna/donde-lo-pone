import hashlib
import os

import psycopg
from psycopg.types.json import Jsonb

from base_datos import conectar
from modelo import INSTRUCCIONES_RESPUESTA, INSTRUCCIONES_TERMINOS

# Las respuestas dependen de la fecha (los sueldos cambian de año), por eso caducan
LEER = """
SELECT respuesta FROM respuestas
WHERE clave = %s
  AND creada > now() - interval '7 days'
  AND date_part('year', creada) = date_part('year', now())
"""

GUARDAR = """
INSERT INTO respuestas (clave, respuesta) VALUES (%s, %s)
ON CONFLICT (clave) DO UPDATE SET respuesta = EXCLUDED.respuesta, creada = now()
"""


def calcular_clave(pregunta, idioma):
    # Se guarda un resumen de la pregunta, no lo que ha escrito la persona
    palabras = pregunta.lower().split()
    # Con las instrucciones y el modelo dentro, al cambiarlos no sirven las respuestas viejas
    instrucciones = INSTRUCCIONES_TERMINOS + INSTRUCCIONES_RESPUESTA
    modelo = os.environ.get("GROQ_MODEL", "")
    texto = modelo + instrucciones + idioma + ":" + " ".join(palabras)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def leer_respuesta(pregunta, idioma):
    try:
        with conectar() as conexion:
            fila = conexion.execute(LEER, (calcular_clave(pregunta, idioma),)).fetchone()
    except psycopg.Error as error:
        print("Error al leer la respuesta guardada:", error)
        return None
    if fila is None:
        return None
    return fila[0]


def guardar_respuesta(pregunta, idioma, resultado):
    try:
        with conectar() as conexion:
            conexion.execute(GUARDAR, (calcular_clave(pregunta, idioma), Jsonb(resultado)))
    except psycopg.Error as error:
        print("Error al guardar la respuesta:", error)
