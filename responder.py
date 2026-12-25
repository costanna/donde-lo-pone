import json
import re

from buscar import buscar, buscar_por_titulo
from modelo import redactar, sacar_terminos

LONGITUD_MINIMA_CITA = 20

# La única subida de nivel que el convenio fija por tiempo
SUBIDA_POR_TIEMPO = "Disposición adicional séptima"

with open("datos/convenio.json", encoding="utf-8") as archivo:
    ARTICULOS = {articulo["id"]: articulo for articulo in json.load(archivo)}

NO_LO_SE = {"encontrada": False, "respuesta": "", "citas": []}


def encontrar_literal(cita, texto):
    """Devuelve el trozo del texto original que coincide con la cita, o None."""
    palabras = []
    for palabra in cita.split():
        palabras.append(re.escape(palabra))
    coincidencia = re.search(r"\s+".join(palabras), texto, re.IGNORECASE)
    if coincidencia is None:
        return None
    return coincidencia.group(0)


def validar_citas(citas, fragmentos):
    validas = []
    if not isinstance(citas, list):
        return validas

    for cita in citas:
        if not isinstance(cita, dict):
            continue
        numero = cita.get("fuente")
        texto = str(cita.get("texto", "")).strip()
        if not isinstance(numero, int) or numero < 1 or numero > len(fragmentos):
            continue
        if len(texto) < LONGITUD_MINIMA_CITA:
            continue
        fragmento = fragmentos[numero - 1]
        literal = encontrar_literal(texto, fragmento["texto"])
        if literal is None:
            continue
        articulo = ARTICULOS[fragmento["articulo_id"]]
        validas.append({
            "id": articulo["id"],
            "numero": articulo["numero"],
            "texto": literal,
        })
    return validas


def responder(pregunta, idioma):
    terminos = sacar_terminos(pregunta)
    if not terminos:
        return NO_LO_SE

    fragmentos = buscar(terminos)
    if not fragmentos:
        return NO_LO_SE

    # La búsqueda la trae, pero el modelo a veces la ignora si no va la primera
    if "ascensos" in terminos:
        fragmentos = buscar_por_titulo(SUBIDA_POR_TIEMPO) + fragmentos

    datos = redactar(pregunta, fragmentos, idioma)
    citas = validar_citas(datos.get("citas", []), fragmentos)
    respuesta = str(datos.get("respuesta", "")).strip()

    # Sin una cita comprobada no se enseña la respuesta, aunque suene bien
    if not citas or respuesta == "":
        return NO_LO_SE

    return {"encontrada": True, "respuesta": respuesta, "citas": citas}
