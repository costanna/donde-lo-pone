import json
import sys

import psycopg
from dotenv import load_dotenv

from base_datos import conectar

# Un artículo largo no cabe entero en la petición al modelo, por eso se trocea
TAMANO_MAXIMO = 2500

TABLAS = """
DROP TABLE IF EXISTS fragmentos;
CREATE TABLE fragmentos (
    id serial PRIMARY KEY,
    articulo_id int NOT NULL,
    titulo text NOT NULL,
    texto text NOT NULL,
    busqueda tsvector GENERATED ALWAYS AS (to_tsvector('spanish', titulo || ' ' || texto)) STORED
);
CREATE INDEX fragmentos_busqueda ON fragmentos USING gin (busqueda);
DROP TABLE IF EXISTS respuestas;
CREATE TABLE respuestas (
    clave text PRIMARY KEY,
    respuesta jsonb NOT NULL,
    creada timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS uso (
    dia date PRIMARY KEY,
    total int NOT NULL
);
"""


def trocear(texto):
    trozos = []
    actual = ""
    for parrafo in texto.split("\n"):
        if actual != "" and len(actual) + len(parrafo) > TAMANO_MAXIMO:
            trozos.append(actual)
            actual = ""
        if actual == "":
            actual = parrafo
        else:
            actual = actual + "\n" + parrafo
    if actual != "":
        trozos.append(actual)
    return trozos


def guardar(articulos):
    try:
        with conectar() as conexion:
            conexion.execute(TABLAS)
            for articulo in articulos:
                for trozo in trocear(articulo["texto"]):
                    conexion.execute(
                        "INSERT INTO fragmentos (articulo_id, titulo, texto) VALUES (%s, %s, %s)",
                        (articulo["id"], articulo["titulo"], trozo),
                    )
    except psycopg.Error:
        print("No se ha podido guardar el convenio en la base de datos")
        raise


if __name__ == "__main__":
    # Sin esto Windows rompe los acentos al redirigir la salida
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv()
    with open("datos/convenio.json", encoding="utf-8") as archivo:
        guardar(json.load(archivo))
    print("Convenio guardado")
