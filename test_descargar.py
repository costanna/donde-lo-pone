from descargar import separar_articulos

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
