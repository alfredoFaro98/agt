"""Test di src/strategico.py (punto 1).  Esecuzione (dalla cartella progetto):  pytest

Cosa si controlla:
1. la proprietà chiesta dalla traccia: PNE = minimal network security set,
   verificata per forza bruta su tutti i profili di grafi piccoli;
2. il gioco è un potential game esatto (payoff e potenziale variano insieme);
3. i tre algoritmi si fermano sempre in un minimal security set, su tutte le
   classi di grafi della traccia e con seed diversi;
4. la BRD riproduce l'andamento della figura della traccia (Iteration 0-2).
"""
from itertools import combinations

import networkx as nx
import pytest

from src.grafi import (
    S_TRACCIA, grafo_barabasi_albert, grafo_erdos_renyi, grafo_regolare,
    grafo_traccia, is_minimal, is_security_set,
)
from src.strategico import (
    best_response, best_response_dynamics, fictitious_play, insieme_da_profilo,
    is_pure_nash, payoff, potenziale, profilo_da_insieme, regret_matching,
    tutti_i_pne,
)

ALGORITMI = [best_response_dynamics, fictitious_play, regret_matching]

# Grafi piccoli per la forza bruta: casi limite (nodo isolato, stella,
# completo) e un esemplare di ogni classe chiesta dalla traccia.
GRAFI_PICCOLI = [
    nx.path_graph(6), nx.cycle_graph(7), nx.star_graph(5), nx.complete_graph(5),
    nx.petersen_graph(), nx.empty_graph(3),
    grafo_erdos_renyi(10, 0.3, seed=1), grafo_barabasi_albert(10, 2, seed=2),
    grafo_regolare(3, 10, seed=3),
]


def tutti_i_minimal_set(G):
    """Tutti i minimal security set di G, per forza bruta."""
    nodi = list(G.nodes)
    return {frozenset(S) for k in range(len(nodi) + 1)
            for S in combinations(nodi, k) if is_minimal(G, S)}


# --- 1. PNE = minimal network security set -----------------------------------

@pytest.mark.parametrize("G", GRAFI_PICCOLI)
def test_pne_coincidono_con_i_minimal_set(G):
    assert set(tutti_i_pne(G)) == tutti_i_minimal_set(G)


@pytest.mark.parametrize("c, alfa", [(0.1, 1.0), (0.9, 1.0), (3.0, 7.0)])
def test_vale_per_ogni_scelta_di_c_minore_di_alfa(c, alfa):
    G = grafo_erdos_renyi(9, 0.35, seed=4)
    assert set(tutti_i_pne(G, c, alfa)) == tutti_i_minimal_set(G)


@pytest.mark.parametrize("c, alfa", [(1.0, 1.0), (2.0, 1.0), (0.0, 1.0)])
def test_parametri_fuori_dal_vincolo_rifiutati(c, alfa):
    G = nx.path_graph(3)
    with pytest.raises(ValueError):
        best_response(G, {0: 0, 1: 0, 2: 0}, 0, c, alfa)


def test_insieme_rosso_della_traccia_e_un_pne():
    G = grafo_traccia()
    assert is_pure_nash(G, profilo_da_insieme(G, S_TRACCIA))


def test_regola_della_best_response():
    # cammino 0-1-2: il nodo 1 entra se almeno un vicino è fuori, esce se sono tutti dentro
    G = nx.path_graph(3)
    assert best_response(G, {0: 0, 1: 0, 2: 1}, 1) == 1
    assert best_response(G, {0: 1, 1: 1, 2: 1}, 1) == 0


# --- 2. potential game esatto ------------------------------------------------

@pytest.mark.parametrize("G", [nx.petersen_graph(), grafo_barabasi_albert(12, 2, seed=5)])
def test_potenziale_esatto(G):
    """Per ogni profilo di un campione e ogni nodo: delta payoff == delta potenziale."""
    import random
    rng = random.Random(0)
    for _ in range(50):
        s = {i: rng.randint(0, 1) for i in G.nodes}
        for i in G.nodes:
            t = dict(s)
            t[i] = 1 - s[i]
            assert payoff(G, t, i) - payoff(G, s, i) == pytest.approx(
                potenziale(G, t) - potenziale(G, s))


# --- 3. gli algoritmi trovano sempre un minimal security set -----------------

GRAFI_ALGORITMI = [
    grafo_traccia(),
    grafo_regolare(3, 40, seed=1), grafo_regolare(4, 30, seed=2),
    grafo_erdos_renyi(40, 0.1, seed=3), grafo_erdos_renyi(30, 0.3, seed=4),
    grafo_barabasi_albert(50, 2, seed=5), grafo_barabasi_albert(40, 4, seed=6),
    nx.complete_graph(8), nx.star_graph(10), nx.cycle_graph(9), nx.empty_graph(4),
]


@pytest.mark.parametrize("algoritmo", ALGORITMI, ids=lambda f: f.__name__)
@pytest.mark.parametrize("G", GRAFI_ALGORITMI, ids=lambda G: G.graph.get("nome", str(G)))
def test_algoritmo_converge_a_un_minimal_set(algoritmo, G):
    for seed in range(5):
        r = algoritmo(G, seed=seed)
        assert r.convergenza, (algoritmo.__name__, seed)
        assert is_pure_nash(G, r.profilo)
        assert is_minimal(G, r.insieme)
        assert r.storia[-1] == r.insieme


@pytest.mark.parametrize("algoritmo", ALGORITMI, ids=lambda f: f.__name__)
def test_seed_rende_ripetibile(algoritmo):
    G = grafo_erdos_renyi(30, 0.15, seed=7)
    assert algoritmo(G, seed=11).storia == algoritmo(G, seed=11).storia


@pytest.mark.parametrize("algoritmo", ALGORITMI, ids=lambda f: f.__name__)
def test_partendo_da_un_equilibrio_non_si_muove(algoritmo):
    G = grafo_traccia()
    r = algoritmo(G, s0=S_TRACCIA, seed=0)
    assert r.convergenza
    assert r.insieme == S_TRACCIA
    assert r.iterazioni == 0


@pytest.mark.parametrize("algoritmo", ALGORITMI, ids=lambda f: f.__name__)
def test_partendo_da_tutti_dentro(algoritmo):
    G = grafo_regolare(3, 20, seed=8)
    r = algoritmo(G, s0=set(G.nodes), seed=0)
    assert r.convergenza and is_minimal(G, r.insieme)


def test_profilo_iniziale_incompleto_rifiutato():
    G = nx.path_graph(3)
    with pytest.raises(ValueError):
        best_response_dynamics(G, s0={0: 1})


# --- 4. la figura della traccia ----------------------------------------------

def test_brd_come_nella_figura_della_traccia():
    """Nella figura la BRD parte da tutti bianchi e si ferma dopo 2 iterazioni.

    L'ordine dei nodi del docente non è noto, quindi qui si controlla la
    forma dell'andamento: si parte dall'insieme vuoto, a ogni giro si
    arriva a un security set, l'ultimo è minimale, e servono pochi giri.
    """
    G = grafo_traccia()
    r = best_response_dynamics(G, seed=0)
    assert r.storia[0] == frozenset()
    # Dopo ogni giro è già un security set: chi resta fuori ha trovato tutti
    # i vicini dentro, e quei vicini non possono più uscire, perché hanno
    # un vicino fuori.
    for S in r.storia[1:]:
        assert is_security_set(G, S)
    assert r.convergenza and is_minimal(G, r.insieme)
    assert r.iterazioni <= 4
    assert insieme_da_profilo(r.profilo) == r.insieme
