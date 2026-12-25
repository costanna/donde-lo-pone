import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://www.boe.es/diario_boe/xml.php?id=BOE-A-2025-7766"
# Las tablas del anexo se sustituyeron en abril de 2026, por eso salen de otra resolución
URL_TABLAS = "https://www.boe.es/diario_boe/xml.php?id=BOE-A-2026-9024"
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


def buscar_nombres_de_areas(xml):
    nombres = {}
    for parrafo in ET.fromstring(xml).find("texto").iter("p"):
        contenido = " ".join("".join(parrafo.itertext()).split())
        area = re.match(r"(Área \d)\. (.+)", contenido)
        if area:
            nombres[area.group(1)] = area.group(2)
    return nombres


def separar_tablas(xml, nombres_de_areas):
    lineas = {}
    area = ""

    for fila in ET.fromstring(xml).find("texto").iter("tr"):
        celdas = []
        for celda in fila:
            celdas.append(" ".join("".join(celda.itertext()).split()))

        # Las filas de cabecera no acaban en un importe
        if len(celdas) < 7 or re.match(r"[\d.]+,\d\d$", celdas[-1]) is None:
            continue

        nombre = celdas[:-6]
        base_2026, plus_2026, total_2026, base_2027, plus_2027, total_2027 = celdas[-6:]

        if len(nombre) == 1:
            grupo = "Titulados"
            puesto = nombre[0].rstrip(".")
        else:
            # El área solo aparece en su primera fila
            if len(nombre) == 3:
                area = re.match(r"Área \d", nombre[0]).group(0)
            grupo = area
            puesto = f"{area}, grupo {nombre[-2]}, nivel {nombre[-1]}"

        linea = (
            f"{puesto}: en 2026, {total_2026} euros brutos al año "
            f"(salario base {base_2026} y plus convenio {plus_2026}); "
            f"en 2027, {total_2027} euros."
        )
        lineas.setdefault(grupo, []).append({
            "puesto": puesto,
            "base_2026": base_2026,
            "plus_2026": plus_2026,
            "total_2026": total_2026,
            "total_2027": total_2027,
            "linea": linea,
        })

    apartados = []
    for grupo, filas in lineas.items():
        descripcion = nombres_de_areas.get(grupo, "")
        textos = []
        for fila in filas:
            textos.append(fila["linea"])
        apartados.append({
            "numero": f"Anexo I, {grupo}",
            "titulo": f"Anexo I, {grupo}. Tablas salariales (sueldos) 2026 y 2027. {descripcion}".strip(),
            "texto": "\n".join(textos),
            "filas": filas,
        })
    return apartados


def descargar(url):
    with urllib.request.urlopen(url) as respuesta:
        return respuesta.read()


if __name__ == "__main__":
    # Sin esto Windows rompe los acentos al redirigir la salida
    sys.stdout.reconfigure(encoding="utf-8")
    xml = descargar(URL)
    articulos = separar_articulos(xml)
    for apartado in separar_tablas(descargar(URL_TABLAS), buscar_nombres_de_areas(xml)):
        apartado["id"] = len(articulos) + 1
        articulos.append(apartado)
    with open(SALIDA, "w", encoding="utf-8") as archivo:
        json.dump(articulos, archivo, ensure_ascii=False, indent=1)
    print(len(articulos), "apartados guardados en", SALIDA)
