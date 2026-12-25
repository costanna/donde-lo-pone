import responder
from responder import validar_citas

FRAGMENTOS = [{"articulo_id": 1, "texto": "Las vacaciones serán de 23 días\nlaborables al año."}]


def test_acepta_una_cita_literal_aunque_cambien_los_saltos_de_linea():
    citas = [{"fuente": 1, "texto": "serán de 23 días laborables"}]

    validas = validar_citas(citas, FRAGMENTOS)

    assert validas[0]["texto"] == "serán de 23 días\nlaborables"


def test_rechaza_una_cita_inventada():
    citas = [{"fuente": 1, "texto": "serán de 30 días laborables"}]

    assert validar_citas(citas, FRAGMENTOS) == []


def test_rechaza_una_fuente_que_no_se_ha_recuperado():
    citas = [{"fuente": 2, "texto": "serán de 23 días laborables"}]

    assert validar_citas(citas, FRAGMENTOS) == []


def test_aguanta_citas_con_otra_forma():
    assert validar_citas(["texto suelto"], FRAGMENTOS) == []
    assert validar_citas(None, FRAGMENTOS) == []


def test_rechaza_una_cita_demasiado_corta():
    citas = [{"fuente": 1, "texto": "23 días"}]

    assert validar_citas(citas, FRAGMENTOS) == []


def test_sin_cita_valida_no_hay_respuesta(monkeypatch):
    monkeypatch.setattr(responder, "sacar_terminos", lambda pregunta: ["vacaciones"])
    monkeypatch.setattr(responder, "buscar", lambda terminos: FRAGMENTOS)
    monkeypatch.setattr(
        responder, "redactar", lambda *datos: {"respuesta": "Son 30 días.", "citas": []}
    )

    assert responder.responder("¿Cuántas vacaciones hay?", "es") == responder.NO_LO_SE


def test_sin_articulos_no_se_llama_al_modelo(monkeypatch):
    monkeypatch.setattr(responder, "sacar_terminos", lambda pregunta: ["unicornios"])
    monkeypatch.setattr(responder, "buscar", lambda terminos: [])

    assert responder.responder("¿Hay unicornios?", "es") == responder.NO_LO_SE


def test_al_preguntar_por_ascensos_la_subida_por_tiempo_va_la_primera(monkeypatch):
    recibidos = []

    def redactar_de_prueba(pregunta, fragmentos, idioma):
        recibidos.extend(fragmentos)
        return {"respuesta": "", "citas": []}

    monkeypatch.setattr(responder, "sacar_terminos", lambda pregunta: ["ascensos"])
    monkeypatch.setattr(responder, "buscar", lambda terminos: FRAGMENTOS)
    monkeypatch.setattr(responder, "buscar_por_titulo", lambda comienzo: [{"titulo": comienzo}])
    monkeypatch.setattr(responder, "redactar", redactar_de_prueba)

    responder.responder("¿Cuándo me suben?", "es")

    assert recibidos[0]["titulo"] == responder.SUBIDA_POR_TIEMPO
