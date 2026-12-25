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


def _widget(lista, etichetta):
    return next(w for w in lista if w.label == etichetta)


def test_app_punto_2_tutte_le_funzioni_e_i_metodi():
    """Per ogni characteristic function e ogni metodo si ottiene un minimal set."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    for i in range(3):
        _widget(at.selectbox, "Characteristic function").select_index(i).run()
        for metodo in _widget(at.selectbox, "Metodo di calcolo").options:
            _widget(at.selectbox, "Metodo di calcolo").set_value(metodo).run()
            assert not at.exception, (i, metodo)
            assert any("dallo Shapley value" in s.value for s in at.success), (i, metodo)


def test_app_punto_3_come_nel_report():
    """Con i valori iniziali si ritrovano i numeri del report sul grafo della traccia."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert _widget(at.metric, "Social welfare (ottimo)").value == "9.83"
    assert _widget(at.metric, "Senza vendor").value == "1 su 13"
    _widget(at.toggle, "Articoli limitati").set_value(True).run()
    assert not at.exception
    assert _widget(at.metric, "Social welfare (ottimo)").value == "4.87"
    assert _widget(at.metric, "Senza vendor").value == "4 su 13"


def test_app_casi_limite_dei_grafi():
    """Grado >= nodi: messaggio di errore. Grafo senza archi: nessun giocatore."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.selectbox[0].set_value("Regolare").run()
    _widget(at.sidebar.slider, "Nodi").set_value(4)
    _widget(at.sidebar.slider, "Grado").set_value(6).run()
    assert not at.exception and at.error
    at.sidebar.selectbox[0].set_value("Erdős-Rényi").run()
    _widget(at.sidebar.slider, "Probabilità di arco p").set_value(0.0).run()
    assert not at.exception and at.info


def test_app_guida_nella_barra_laterale():
    """La guida c'è, e resta visibile anche quando il grafo scelto non è valido."""
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert len(at.sidebar.expander) == 6
    at.sidebar.selectbox[0].set_value("Regolare").run()
    _widget(at.sidebar.slider, "Nodi").set_value(4)
    _widget(at.sidebar.slider, "Grado").set_value(6).run()
    assert at.error and len(at.sidebar.expander) == 6
