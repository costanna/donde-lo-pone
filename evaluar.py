import json
import sys
import time

from dotenv import load_dotenv

from buscar import buscar
from modelo import sacar_terminos
from responder import responder

load_dotenv()

# El plan gratuito del modelo limita las peticiones por minuto
PAUSA_SEGUNDOS = 60


def evaluar():
    with open("evals/preguntas.json", encoding="utf-8") as archivo:
        preguntas = json.load(archivo)

    busquedas = 0
    aciertos_busqueda = 0
    aciertos_respuesta = 0

    for caso in preguntas:
        esperado = caso["articulo"]

        # La búsqueda se mide aparte para saber dónde está el fallo
        if esperado is not None:
            busquedas += 1
            titulos = []
            for fragmento in buscar(sacar_terminos(caso["pregunta"])):
                titulos.append(fragmento["titulo"])
            if any(titulo.startswith(esperado + ".") for titulo in titulos):
                aciertos_busqueda += 1

        resultado = responder(caso["pregunta"], caso["idioma"])
        citados = []
        for cita in resultado["citas"]:
            citados.append(cita["numero"])

        if esperado is None:
            bien = not resultado["encontrada"]
        else:
            bien = esperado in citados
        if bien:
            aciertos_respuesta += 1

        print("OK  " if bien else "MAL ", caso["tipo"], caso["pregunta"], citados)
        time.sleep(PAUSA_SEGUNDOS)

    print(f"Búsqueda: {aciertos_busqueda} de {busquedas}")
    print(f"Cita el artículo esperado o dice que no lo sabe: {aciertos_respuesta} de {len(preguntas)}")


if __name__ == "__main__":
    # Sin esto Windows rompe los acentos al redirigir la salida
    sys.stdout.reconfigure(encoding="utf-8")
    evaluar()
