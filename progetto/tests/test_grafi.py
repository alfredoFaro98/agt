"""Test di src/grafi.py.  Esecuzione (dalla cartella progetto):  pytest"""
from itertools import combinations

import networkx as nx
import pytest

from src.grafi import (
    S_TRACCIA, archi_scoperti, grafo_barabasi_albert, grafo_erdos_renyi,
    grafo_regolare, grafo_traccia, is_minimal, is_security_set, leggi_edgelist,
    nodi_superflui,
)


def is_minimal_da_definizione(G, S):
    """La definizione della traccia, alla lettera: S è un security set e
    S \\ {i} non lo è, per ogni i in S."""
    return is_security_set(G, S) and all(not is_security_set(G, S - {i}) for i in S)


# --- il grafo della traccia --------------------------------------------------

def test_grafo_traccia_3_regolare():
    G = grafo_traccia()
    assert G.number_of_nodes() == 20
    assert G.number_of_edges() == 30
    assert {d for _, d in G.degree} == {3}


def test_insieme_rosso_della_figura_e_minimale():
    G = grafo_traccia()
    assert is_security_set(G, S_TRACCIA)
    assert is_minimal(G, S_TRACCIA)


def test_togliere_una_guardia_scopre_archi():
    G = grafo_traccia()
    for i in S_TRACCIA:
        assert archi_scoperti(G, S_TRACCIA - {i}), i


def test_guardia_in_piu_e_superflua():
    G = grafo_traccia()
    S = set(S_TRACCIA) | {12}
    assert is_security_set(G, S)
    assert not is_minimal(G, S)
    assert 12 in nodi_superflui(G, S)


# --- is_minimal coincide con la definizione della traccia --------------------

@pytest.mark.parametrize("G", [
    nx.path_graph(5), nx.cycle_graph(6), nx.star_graph(4), nx.complete_graph(4),
    nx.petersen_graph(), grafo_erdos_renyi(8, 0.4, seed=3),
])
def test_is_minimal_uguale_alla_definizione_su_tutti_i_sottoinsiemi(G):
    nodi = list(G.nodes)
    for k in range(len(nodi) + 1):
        for S in combinations(nodi, k):
            S = set(S)
            assert is_minimal(G, S) == is_minimal_da_definizione(G, S), S


def test_minimale_non_vuol_dire_minimo():
    G = nx.star_graph(5)            # centro 0, foglie 1..5
    assert is_minimal(G, {0})
    assert is_minimal(G, {1, 2, 3, 4, 5})


# --- casi limite ------------------------------------------------------------

def test_grafo_senza_archi():
    G = nx.empty_graph(3)
    assert is_security_set(G, set())
    assert is_minimal(G, set())
    assert not is_minimal(G, {0})   # un nodo isolato è sempre superfluo


def test_insieme_vuoto_non_copre_un_arco():
    assert not is_security_set(nx.path_graph(2), set())


# --- generatori -------------------------------------------------------------

def test_generatori_ripetibili_con_seed():
    for gen, args in [(grafo_regolare, (3, 20)), (grafo_erdos_renyi, (20, 0.2)),
                      (grafo_barabasi_albert, (20, 2))]:
        assert nx.utils.graphs_equal(gen(*args, seed=7), gen(*args, seed=7))


def test_grafo_regolare():
    G = grafo_regolare(4, 12, seed=1)
    assert {d for _, d in G.degree} == {4}


# --- lettura dei file SNAP --------------------------------------------------

def test_leggi_edgelist_snap(tmp_path):
    f = tmp_path / "rete.txt"
    f.write_text("# Directed graph\n# FromNodeId\tToNodeId\n1\t2\n2\t1\n2\t3\n3\t3\n",
                 encoding="utf-8")
    G = leggi_edgelist(f)
    assert sorted(G.nodes) == [1, 2, 3]                 # interi, non stringhe
    assert sorted(map(sorted, G.edges)) == [[1, 2], [2, 3]]   # niente doppioni né cappi
    assert not G.is_directed()
