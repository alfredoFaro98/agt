"""Test di src/coalizionale.py (punto 2).  Esecuzione (dalla cartella progetto):  pytest

Cosa si controlla:
1. le tre characteristic function dicono davvero se C è un NSS;
2. i tre modi di calcolare v (definizione, marginali, maschere) coincidono;
3. Shapley esatto = definizione (media su tutte le n! permutazioni);
4. le formule chiuse ottenute con l'additività = Shapley esatto;
5. additività: lo Shapley della somma è la somma degli Shapley;
6. Monte Carlo converge allo Shapley esatto;
7. dallo Shapley value si ottiene sempre un minimal NSS (quindi un PNE).
"""
import random
from itertools import combinations, permutations

import networkx as nx
import pytest

from src.coalizionale import (
    FUNZIONI, V_ARCHI, V_COPERTURA, V_PROTETTI, FunzioneCaratteristica,
    minimal_set_da_shapley, shapley_esatto, shapley_formula, shapley_monte_carlo,
    somma,
)
from src.grafi import (
    grafo_barabasi_albert, grafo_erdos_renyi, grafo_regolare, grafo_traccia,
    is_minimal, is_security_set,
)
from src.strategico import is_pure_nash, profilo_da_insieme

TUTTE = list(FUNZIONI.values())

PICCOLI = [
    nx.path_graph(5), nx.cycle_graph(6), nx.star_graph(4), nx.complete_graph(4),
    nx.empty_graph(3), nx.Graph([(0, 1), (2, 3), (3, 4)]),  # due componenti
    grafo_erdos_renyi(7, 0.4, seed=1), grafo_barabasi_albert(7, 2, seed=2),
]


def shapley_da_definizione(G, v):
    """Media dei contributi marginali su TUTTE le permutazioni (solo grafi minuscoli)."""
    nodi = list(G.nodes)
    totale = {i: 0.0 for i in nodi}
    perm = list(permutations(nodi))
    for ordine in perm:
        prima = v(G, ())
        for k, i in enumerate(ordine):
            dopo = v(G, ordine[:k + 1])
            totale[i] += dopo - prima
            prima = dopo
    return {i: t / len(perm) for i, t in totale.items()}


def uguali(a, b, tol=1e-9):
    return a.keys() == b.keys() and all(abs(a[i] - b[i]) <= tol for i in a)


# --- 1. le characteristic function riconoscono un NSS -------------------------

@pytest.mark.parametrize("G", PICCOLI[:6])
def test_massimo_solo_sui_security_set(G):
    nodi = list(G.nodes)
    pieno = {f.nome: f(G, nodi) for f in TUTTE}
    for k in range(len(nodi) + 1):
        for C in combinations(nodi, k):
            nss = is_security_set(G, C)
            for f in TUTTE:
                assert (f(G, C) == pieno[f.nome]) == nss, (f.nome, C)


# --- 2. definizione, marginali e maschere coincidono --------------------------

@pytest.mark.parametrize("f", TUTTE, ids=lambda f: f.nome)
@pytest.mark.parametrize("G", PICCOLI)
def test_marginali_coerenti_con_la_definizione(f, G):
    rng = random.Random(0)
    nodi = list(G.nodes)
    for _ in range(20):
        ordine = nodi[:]
        rng.shuffle(ordine)
        contributi = f.marginali(G, ordine)
        for k, i in enumerate(ordine):
            assert contributi[i] == f(G, ordine[:k + 1]) - f(G, ordine[:k])


@pytest.mark.parametrize("f", TUTTE, ids=lambda f: f.nome)
@pytest.mark.parametrize("G", PICCOLI)
def test_maschere_coerenti_con_la_definizione(f, G):
    import numpy as np
    nodi = list(G.nodes)
    maschere = np.arange(1 << len(nodi), dtype=np.int64)
    valori = f.su_maschere(G, nodi, maschere)
    for m in range(1 << len(nodi)):
        C = [nodi[k] for k in range(len(nodi)) if m >> k & 1]
        assert valori[m] == f(G, C)


# --- 3-4. Shapley esatto, definizione, formule chiuse -------------------------

@pytest.mark.parametrize("f", TUTTE, ids=lambda f: f.nome)
@pytest.mark.parametrize("G", PICCOLI)
def test_shapley_esatto_uguale_alla_definizione(f, G):
    assert uguali(shapley_esatto(G, f), shapley_da_definizione(G, f))


@pytest.mark.parametrize("f", [V_ARCHI, V_PROTETTI], ids=lambda f: f.nome)
@pytest.mark.parametrize("G", PICCOLI + [grafo_traccia(), grafo_regolare(3, 14, seed=3)])
def test_formula_chiusa_uguale_allo_shapley_esatto(f, G):
    assert uguali(shapley_formula(G, f), shapley_esatto(G, f))


def test_shapley_archi_e_mezzo_grado():
    G = nx.star_graph(5)  # centro 0 con 5 foglie
    phi = shapley_formula(G, V_ARCHI)
    assert phi[0] == 2.5 and all(phi[i] == 0.5 for i in range(1, 6))


@pytest.mark.parametrize("f", TUTTE, ids=lambda f: f.nome)
def test_efficienza(f):
    """La somma degli Shapley value è v(N) - v(vuoto)."""
    G = grafo_erdos_renyi(10, 0.3, seed=4)
    phi = shapley_esatto(G, f)
    assert sum(phi.values()) == pytest.approx(f(G, G.nodes) - f(G, ()))


def test_copertura_senza_formula_chiusa():
    with pytest.raises(ValueError):
        shapley_formula(nx.path_graph(3), V_COPERTURA)


def test_esatto_rifiuta_grafi_grandi():
    with pytest.raises(ValueError):
        shapley_esatto(nx.path_graph(30), V_ARCHI)


# --- 5. additività ---------------------------------------------------------

def test_additivita():
    G = grafo_erdos_renyi(9, 0.35, seed=5)
    v = somma([V_COPERTURA, V_ARCHI, V_PROTETTI], [2.0, 0.5, 1.0])
    atteso = {i: 2.0 * a + 0.5 * b + 1.0 * c for i, a, b, c in zip(
        G.nodes, shapley_esatto(G, V_COPERTURA).values(),
        shapley_esatto(G, V_ARCHI).values(), shapley_esatto(G, V_PROTETTI).values())}
    assert uguali(shapley_esatto(G, v), atteso)
    # senza v_copertura la somma ha ancora una formula chiusa
    w = somma([V_ARCHI, V_PROTETTI])
    assert uguali(shapley_formula(G, w), shapley_esatto(G, w))


def test_funzione_definita_al_momento():
    """Una characteristic function con la sola definizione funziona lo stesso (ripieghi generici)."""
    G = nx.path_graph(4)
    quadrato = FunzioneCaratteristica("quadrato", lambda G, C: float(len(C) ** 2))
    assert uguali(shapley_esatto(G, quadrato), shapley_da_definizione(G, quadrato))
    # Gioco additivo v(C) = somma dei pesi: ogni contributo marginale è il peso del
    # nodo, qualunque sia l'ordine, quindi anche la stima Monte Carlo è esatta.
    additivo = FunzioneCaratteristica("additivo", lambda G, C: float(sum(i + 1 for i in C)))
    stima = shapley_monte_carlo(G, additivo, campioni=50, seed=0)
    assert uguali(stima, {i: float(i + 1) for i in G})


# --- 6. Monte Carlo ---------------------------------------------------------

@pytest.mark.parametrize("f", TUTTE, ids=lambda f: f.nome)
def test_monte_carlo_converge(f):
    """Tolleranza statistica: un contributo marginale sta in un intervallo di
    ampiezza al più 1 + grado massimo (vale per tutte e tre le funzioni), quindi
    la deviazione standard della media su N campioni è al più ampiezza/(2 sqrt N)
    (disuguaglianza di Popoviciu). Si chiede un errore entro 4 deviazioni standard."""
    G = grafo_traccia()
    N = 4000
    esatto = shapley_esatto(G, f)
    stima = shapley_monte_carlo(G, f, campioni=N, seed=1)
    ampiezza = 1 + max(d for _, d in G.degree)
    assert max(abs(stima[i] - esatto[i]) for i in G) < 4 * ampiezza / (2 * N ** 0.5)


def test_monte_carlo_piu_campioni_meno_errore():
    G = grafo_traccia()
    esatto = shapley_esatto(G, V_COPERTURA)

    def errore(N):
        stima = shapley_monte_carlo(G, V_COPERTURA, campioni=N, seed=2)
        return sum(abs(stima[i] - esatto[i]) for i in G) / len(G)

    assert errore(20_000) < errore(500)


def test_monte_carlo_ripetibile():
    G = grafo_erdos_renyi(30, 0.1, seed=6)
    assert shapley_monte_carlo(G, V_COPERTURA, 100, seed=3) == shapley_monte_carlo(G, V_COPERTURA, 100, seed=3)


# --- 7. dallo Shapley value a un minimal NSS ----------------------------------

GRAFI_MINIMAL = [
    grafo_traccia(), grafo_regolare(3, 40, seed=1), grafo_erdos_renyi(40, 0.1, seed=2),
    grafo_barabasi_albert(50, 2, seed=3), nx.complete_graph(6), nx.star_graph(8),
    nx.empty_graph(4), nx.path_graph(7),
]


@pytest.mark.parametrize("G", GRAFI_MINIMAL, ids=lambda G: G.graph.get("nome", str(G)))
def test_da_shapley_sempre_un_minimal_set_e_un_pne(G):
    stime = {
        "archi": shapley_formula(G, V_ARCHI),
        "protetti": shapley_formula(G, V_PROTETTI),
        "copertura": shapley_monte_carlo(G, V_COPERTURA, campioni=200, seed=0),
    }
    for nome, phi in stime.items():
        S = minimal_set_da_shapley(G, phi)
        assert is_minimal(G, S), nome
        assert is_pure_nash(G, profilo_da_insieme(G, S)), nome


def test_minimal_set_anche_con_phi_casuali():
    """La procedura garantisce la minimalità qualunque sia phi."""
    rng = random.Random(0)
    for seed in range(30):
        G = grafo_erdos_renyi(25, 0.15, seed=seed)
        phi = {i: rng.random() for i in G}
        assert is_minimal(G, minimal_set_da_shapley(G, phi))


def test_stella_sceglie_il_centro():
    G = nx.star_graph(6)
    for f in (V_ARCHI, V_PROTETTI):
        assert minimal_set_da_shapley(G, shapley_formula(G, f)) == {0}
