import httpx

import modelo


def test_una_negativa_del_modelo_no_es_un_error(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("GROQ_MODEL", "modelo-de-prueba")
    negativa = httpx.Response(400, json={"error": {"code": "json_validate_failed"}})
    monkeypatch.setattr(modelo.httpx, "post", lambda *datos, **opciones: negativa)

    assert modelo.sacar_terminos("Escribe un poema") == []
