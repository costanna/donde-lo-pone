from fastapi.testclient import TestClient

import app

cliente = TestClient(app.app)


def test_rechaza_una_pregunta_demasiado_larga():
    respuesta = cliente.post("/api/preguntar", json={"pregunta": "a" * 301})

    assert respuesta.status_code == 422


def test_corta_al_pasar_el_cupo_diario(monkeypatch):
    monkeypatch.setattr(app, "sumar_uso", lambda: app.PREGUNTAS_AL_DIA + 1)

    respuesta = cliente.post("/api/preguntar", json={"pregunta": "¿Cuántas vacaciones hay?"})

    assert respuesta.status_code == 429


def test_devuelve_el_convenio_con_las_tablas():
    apartados = cliente.get("/api/convenio").json()

    assert any(apartado["numero"] == "Anexo I, Área 3" for apartado in apartados)
