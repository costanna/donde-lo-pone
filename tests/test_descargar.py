from scripts.descargar import separar_articulos, separar_tablas

XML = """<documento><texto>
<p class="articulo">Primero.</p>
<p class="capitulo">CAPÍTULO PRELIMINAR</p>
<p class="articulo">Artículo 1. Ámbito.</p>
<p class="parrafo">Texto del uno.</p>
<p class="articulo">«Artículo 25. Ley citada.</p>
<p class="parrafo">Sigue siendo del uno.</p>
<p class="anexo_num">ANEXO I</p>
<p class="parrafo">Sueldos.</p>
</texto></documento>"""


def test_separa_por_articulos_y_deja_fuera_resolucion_y_anexos():
    articulos = separar_articulos(XML)

    assert len(articulos) == 1
    assert articulos[0]["numero"] == "Artículo 1"
    assert "Sigue siendo del uno." in articulos[0]["texto"]
    assert "Sueldos" not in articulos[0]["texto"]


def test_cada_fila_de_la_tabla_queda_como_una_linea_con_su_area():
    importes = "".join(f"<td>{i}.000,00</td>" for i in range(1, 7))
    xml = (
        "<documento><texto><table>"
        f"<tr><td>Área 3.</td><td>C</td><td>1</td>{importes}</tr>"
        f"<tr><td>C</td><td>2</td>{importes}</tr>"
        "</table></texto></documento>"
    )

    apartados = separar_tablas(xml, {"Área 3": "Desarrollo de software"})

    assert apartados[0]["numero"] == "Anexo I, Área 3"
    assert "Área 3, grupo C, nivel 2: en 2026, 3.000,00 euros" in apartados[0]["texto"]
