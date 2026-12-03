import json
import re
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://www.boe.es/diario_boe/xml.php?id=BOE-A-2025-7766"
SALIDA = "datos/convenio.json"


def separar_articulos(xml):
    raiz = ET.fromstring(xml)
    texto = raiz.find("texto")
    articulos = []
    actual = None
    dentro = False

    for elemento in texto:
        clase = elemento.get("class", "")
        # El BOE usa espacios raros, aquí se dejan todos como espacios normales
        contenido = " ".join("".join(elemento.itertext()).split())

        # Antes del capítulo preliminar está la resolución del BOE
        if clase == "capitulo":
            dentro = True
        # A partir de aquí empiezan los anexos, que no entran
        if clase == "anexo_num":
            break
        if not dentro or contenido == "":
            continue

        # Los títulos entre comillas son de leyes citadas dentro de un artículo
        es_titulo = clase == "articulo" and not contenido.startswith("«")

        if es_titulo:
            actual = {"titulo": contenido, "parrafos": []}
            articulos.append(actual)
        elif actual is not None and clase != "capitulo":
            actual["parrafos"].append(contenido)

    resultado = []
    for posicion, articulo in enumerate(articulos, start=1):
        numero = re.match(r"Artículo \d+( bis)?|Disposición \w+ \w+", articulo["titulo"])
        resultado.append({
            "id": posicion,
            "numero": numero.group(0) if numero else articulo["titulo"],
            "titulo": articulo["titulo"],
            "texto": "\n".join(articulo["parrafos"]),
        })
    return resultado


if __name__ == "__main__":
    with urllib.request.urlopen(URL) as respuesta:
        xml = respuesta.read()
    articulos = separar_articulos(xml)
    with open(SALIDA, "w", encoding="utf-8") as archivo:
        json.dump(articulos, archivo, ensure_ascii=False, indent=1)
    print(len(articulos), "artículos guardados en", SALIDA)
