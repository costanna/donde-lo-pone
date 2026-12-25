from fastapi.testclient import TestClient

import app

cliente = TestClient(app.app)


def test_rechaza_una_pregunta_demasiado_larga():
    respuesta = cliente.post("/api/preguntar", json={"pregunta": "a" * 301})

    assert respuesta.status_code == 422


def test_corta_al_pasar_el_cupo_diario(monkeypatch):
    monkeypatch.setattr(app, "leer_respuesta", lambda pregunta, idioma: None)
    monkeypatch.setattr(app, "sumar_uso", lambda: app.PREGUNTAS_AL_DIA + 1)

    respuesta = cliente.post("/api/preguntar", json={"pregunta": "¿Cuántas vacaciones hay?"})

    assert respuesta.status_code == 429


def test_devuelve_el_convenio_con_las_tablas():
    apartados = cliente.get("/api/convenio").json()

    assert any(apartado["numero"] == "Anexo I, Área 3" for apartado in apartados)


def test_una_respuesta_guardada_no_gasta_cupo(monkeypatch):
    guardada = {"encontrada": True, "respuesta": "Son 23 días.", "citas": []}
    monkeypatch.setattr(app, "leer_respuesta", lambda pregunta, idioma: guardada)
    # Si se contara o se llamara al modelo, estas funciones vacías harían fallar el test
    monkeypatch.setattr(app, "sumar_uso", None)
    monkeypatch.setattr(app, "responder", None)

    respuesta = cliente.post("/api/preguntar", json={"pregunta": "¿Cuántas vacaciones hay?"})

    assert respuesta.json() == guardada


def test_un_no_lo_pone_no_se_guarda(monkeypatch):
    no_lo_pone = {"encontrada": False, "respuesta": "", "citas": []}
    guardadas = []
    monkeypatch.setattr(app, "leer_respuesta", lambda pregunta, idioma: None)
    monkeypatch.setattr(app, "sumar_uso", lambda: 1)
    monkeypatch.setattr(app, "responder", lambda pregunta, idioma: no_lo_pone)
    monkeypatch.setattr(app, "guardar_respuesta", lambda *datos: guardadas.append(datos))

    cliente.post("/api/preguntar", json={"pregunta": "¿Hay unicornios?"})

    assert guardadas == []
