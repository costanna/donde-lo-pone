from psycopg.rows import dict_row

from base_datos import conectar

CONSULTA = """
SELECT articulo_id, titulo, texto
FROM fragmentos, websearch_to_tsquery('spanish', %s) AS pregunta
WHERE busqueda @@ pregunta
ORDER BY ts_rank_cd(busqueda, pregunta, 1) DESC
LIMIT %s
"""


POR_TITULO = """
SELECT articulo_id, titulo, texto
FROM fragmentos
WHERE titulo LIKE %s
ORDER BY id
"""


def buscar_por_titulo(comienzo):
    with conectar() as conexion:
        cursor = conexion.cursor(row_factory=dict_row)
        return cursor.execute(POR_TITULO, (comienzo + "%",)).fetchall()


def buscar(terminos, cuantos=5):
    # Con "or" basta con que aparezca una palabra; el orden lo decide la puntuación
    texto = " or ".join(terminos)
    with conectar() as conexion:
        cursor = conexion.cursor(row_factory=dict_row)
        return cursor.execute(CONSULTA, (texto, cuantos)).fetchall()
