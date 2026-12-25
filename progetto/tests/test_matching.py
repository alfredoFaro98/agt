"""Test di src/matching.py (punto 3).  Esecuzione (dalla cartella progetto):  pytest

Cosa si controlla:
1. i dati casuali rispettano gli intervalli della traccia;
2. la utility: incompatibilità, intervallo, monotonia in prezzo e livello;
3. gli assegnamenti sono ammissibili (compatibilità e capacità);
4. caso 1 e caso 2 sono OTTIMI: confronto con la forza bruta su istanze piccole;
5. relazioni tra i casi: limitato <= infinito, capacità abbondante = infinito,
   ottimo >= greedy, motivi degli unmatched.
"""
from itertools import product

import pytest

from src.matching import (
    Istanza, assegna_capacita_infinita, assegna_capacita_limitata, assegna_greedy,
    genera_istanza, is_ammissibile, matrice_utility, motivi_unmatched,
    social_welfare, utility,
)


def ottimo_forza_bruta(istanza, lam=0.5):
    """Welfare massimo provando tutte le assegnazioni (vendor o nessuno per ognuno)."""
    giocatori = istanza.giocatori
    migliore = 0.0
    for scelte in product([None, *range(istanza.n_vendor)], repeat=len(giocatori)):
        a = dict(zip(giocatori, scelte))
        if is_ammissibile(istanza, a):
            migliore = max(migliore, social_welfare(istanza, a, lam))
    return migliore


# --- 1. dati ----------------------------------------------------------------

def test_intervalli_della_traccia():
    ist = genera_istanza(range(2000), n_vendor=2000, seed=1, capacita_max=4)
    assert all(1 <= b <= 100 for b in ist.budget.values())
    assert all(1 <= p <= 100 for p in ist.prezzo)
    assert all(1 <= l <= 10 for l in ist.livello)
    assert all(1 <= c <= 4 for c in ist.capacita)
    # con tanti dati escono anche gli estremi degli intervalli
    assert min(ist.prezzo) == 1 and max(ist.prezzo) == 100


def test_seed_ripetibile():
    assert genera_istanza("abc", 4, seed=7) == genera_istanza("abc", 4, seed=7)
    assert genera_istanza("abc", 4, seed=7).capacita is None   # caso 1: infiniti


# --- 2. utility ---------------------------------------------------------------

def test_incompatibile_se_prezzo_supera_budget():
    assert utility(50, 51, 10) is None
    assert utility(50, 50, 10) is not None   # prezzo = budget: compatibile


def test_utility_positiva_e_al_massimo_uno():
    for b, p, l in product([1, 37, 100], [1, 20, 100], [1, 5, 10]):
        u = utility(b, p, l)
        if u is not None:
            assert 0 < u <= 1


def test_utility_monotona():
    assert utility(80, 10, 5) > utility(80, 40, 5)    # meno caro: meglio
    assert utility(80, 40, 9) > utility(80, 40, 3)    # più sicuro: meglio
    assert utility(100, 40, 5) > utility(50, 40, 5)   # stesso prezzo pesa meno su chi ha più budget


def test_peso_della_sicurezza():
    assert utility(100, 100, 7, lam=1.0) == pytest.approx(0.7)   # solo sicurezza
    assert utility(100, 25, 7, lam=0.0) == pytest.approx(0.75)   # solo risparmio
    with pytest.raises(ValueError):
        utility(10, 5, 5, lam=1.5)


# --- 3-4. ammissibilità e ottimalità ------------------------------------------

ISTANZE_PICCOLE = [genera_istanza(range(n), k, seed=s, capacita_max=cmax)
                   for s, (n, k, cmax) in enumerate([(5, 2, 2), (6, 3, 1), (6, 2, 3), (4, 3, 1),
                                                    (6, 3, 2), (5, 1, 2), (6, 2, 1), (5, 3, 3)])]


@pytest.mark.parametrize("ist", ISTANZE_PICCOLE)
def test_caso_2_ottimo(ist):
    a = assegna_capacita_limitata(ist)
    assert is_ammissibile(ist, a)
    assert social_welfare(ist, a) == pytest.approx(ottimo_forza_bruta(ist))


@pytest.mark.parametrize("ist", ISTANZE_PICCOLE)
def test_caso_1_ottimo(ist):
    infinita = ist.con_capacita(None)
    a = assegna_capacita_infinita(infinita)
    assert is_ammissibile(infinita, a)
    assert social_welfare(infinita, a) == pytest.approx(ottimo_forza_bruta(infinita))


@pytest.mark.parametrize("seed", range(10))
def test_assegnamenti_ammissibili_su_istanze_grandi(seed):
    ist = genera_istanza(range(60), 8, seed=seed, capacita_max=5)
    for a in (assegna_capacita_limitata(ist), assegna_greedy(ist, seed=seed)):
        assert is_ammissibile(ist, a)
    assert is_ammissibile(ist.con_capacita(None), assegna_capacita_infinita(ist))


# --- 5. relazioni tra i casi --------------------------------------------------

@pytest.mark.parametrize("seed", range(10))
def test_relazioni_tra_i_casi(seed):
    ist = genera_istanza(range(40), 6, seed=seed, capacita_max=4)
    infinito = social_welfare(ist, assegna_capacita_infinita(ist))
    limitato = social_welfare(ist, assegna_capacita_limitata(ist))
    greedy = social_welfare(ist, assegna_greedy(ist, seed=seed))
    assert limitato <= infinito + 1e-9          # meno articoli, mai più welfare
    assert greedy <= limitato + 1e-9            # il planner fa almeno come il greedy
    # capacità abbondante: il caso 2 diventa il caso 1
    abbondante = ist.con_capacita([40] * ist.n_vendor)
    assert social_welfare(abbondante, assegna_capacita_limitata(abbondante)) == pytest.approx(infinito)
    # senza capacità il greedy coincide con l'ottimo del caso 1
    infinita = ist.con_capacita(None)
    assert social_welfare(infinita, assegna_greedy(infinita, seed=seed)) == pytest.approx(infinito)


def test_motivi_unmatched():
    # tre giocatori, un vendor da 30 con un solo articolo
    ist = Istanza(budget={"a": 10, "b": 50, "c": 90}, prezzo=(30,), livello=(5,), capacita=(1,))
    a = assegna_capacita_limitata(ist)
    assert a["a"] is None                              # budget troppo basso
    assert sum(k is not None for k in a.values()) == 1
    motivi = motivi_unmatched(ist, a)
    assert motivi["a"] == "budget"
    assert list(motivi.values()).count("capacità") == 1
    # l'unico articolo va a chi ne trae più utility: "c" (il prezzo pesa meno sul suo budget)
    assert a["c"] == 0


def test_caso_1_unmatched_solo_per_budget():
    ist = genera_istanza(range(100), 3, seed=4)
    motivi = motivi_unmatched(ist, assegna_capacita_infinita(ist))
    assert set(motivi.values()) <= {"budget"}


def test_vendor_senza_articoli_e_casi_limite():
    ist = Istanza(budget={0: 100, 1: 100}, prezzo=(10, 20), livello=(5, 5), capacita=(0, 1))
    a = assegna_capacita_limitata(ist)
    assert is_ammissibile(ist, a) and list(a.values()).count(1) == 1
    assert assegna_capacita_limitata(Istanza({}, (10,), (5,), (1,))) == {}


def test_matrice_utility():
    ist = Istanza(budget={0: 20}, prezzo=(10, 30), livello=(4, 9))
    U = matrice_utility(ist)
    assert U[0, 0] == pytest.approx(0.5 * 0.4 + 0.5 * 0.5) and U[0, 1] == float("-inf")
