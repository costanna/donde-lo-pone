from scripts.guardar import TAMANO_MAXIMO, trocear


def test_trocear_no_pierde_parrafos():
    parrafos = ["a" * 1000, "b" * 1000, "c" * 1000]

    trozos = trocear("\n".join(parrafos))

    assert len(trozos) == 2
    assert "\n".join(trozos) == "\n".join(parrafos)
    for trozo in trozos:
        assert len(trozo) <= TAMANO_MAXIMO + 1
