"""L'interfaccia Streamlit si avvia senza errori (senza browser, con AppTest)."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app" / "app.py")


def test_app_grafo_traccia():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert at.success[0].value == "Minimal network security set"


def test_app_insieme_vuoto_non_e_security_set():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.multiselect[0].set_value([]).run()
    assert not at.exception
    assert at.error[0].value.startswith("Non è un security set")


def test_app_altre_classi_di_grafi():
    for classe in ["Regolare", "Erdős-Rényi", "Barabási-Albert"]:
        at = AppTest.from_file(APP, default_timeout=60).run()
        at.sidebar.selectbox[0].set_value(classe).run()
        assert not at.exception, classe


def test_app_algoritmi_del_punto_1():
    """Ogni algoritmo, da ogni partenza, converge e lo dice.

    I widget si cercano per etichetta: l'ordine degli indici di AppTest mette
    l'area principale prima della barra laterale e non è affidabile.
    """
    at = AppTest.from_file(APP, default_timeout=60).run()

    def widget(lista, etichetta):
        return next(w for w in lista if w.label == etichetta)

    for algoritmo in widget(at.selectbox, "Algoritmo").options:
        for partenza in widget(at.radio, "Partenza").options:
            widget(at.selectbox, "Algoritmo").set_value(algoritmo)
            widget(at.radio, "Partenza").set_value(partenza)
            at.run()
            assert not at.exception, (algoritmo, partenza)
            assert any(s.value.startswith("Convergito") for s in at.success), (algoritmo, partenza)
