"""Punto 2 della traccia: il gioco coalizionale (fase 3 del Gantt, 23-31/12).

Una coalizione C è un insieme di nodi. La characteristic function v(C) deve
dire se C è un network security set o quanto ne è lontana; la traccia chiede
di esplorarne diverse e ricorda che lo Shapley value è additivo (se v è una
somma di funzioni, lo Shapley value è la somma degli Shapley value).

Da fare in fase 3:
    funzioni caratteristiche (più varianti), con la stessa firma v(G, C)
    shapley_esatto(G, v)                  tutte le permutazioni: solo grafi piccoli
    shapley_monte_carlo(G, v, campioni, seed)
    minimal_set_da_shapley(G, phi)        dallo Shapley value a un minimal NSS
"""
from __future__ import annotations

import networkx as nx


def shapley_esatto(G: nx.Graph, v) -> dict:
    raise NotImplementedError("fase 3")


def shapley_monte_carlo(G: nx.Graph, v, campioni: int = 1000, seed: int | None = None) -> dict:
    raise NotImplementedError("fase 3")


def minimal_set_da_shapley(G: nx.Graph, phi: dict) -> set:
    raise NotImplementedError("fase 3")
