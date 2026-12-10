"""Punto 1 della traccia: il gioco strategico (fase 2 del Gantt, 15-22/12).

Giocatori: i nodi del grafo. Azioni: 1 = entro nel security set, 0 = no.
Il payoff va definito in modo che i Pure Nash Equilibria siano esattamente i
minimal network security set. Da questo vincolo segue la best response
richiesta a ogni nodo:
    - se almeno un vicino gioca 0, la best response è 1 (arco scoperto);
    - se tutti i vicini giocano 1, la best response è 0 (sarei superfluo).

Da fare in fase 2:
    payoff(G, s, i)            payoff del nodo i nel profilo s (dict nodo -> 0/1)
    best_response(G, s, i)     azione migliore di i dato il resto del profilo
    is_pure_nash(G, s)         nessun nodo migliora cambiando da solo
    best_response_dynamics(G, s0, seed)
    fictitious_play(G, iterazioni, seed)
    regret_matching(G, iterazioni, seed)
Ogni algoritmo restituisce il profilo finale e la storia delle iterazioni,
per i confronti e per le animazioni.
"""
from __future__ import annotations

import networkx as nx


def payoff(G: nx.Graph, s: dict, i) -> float:
    raise NotImplementedError("fase 2: definizione del gioco e dei payoff")


def best_response(G: nx.Graph, s: dict, i) -> int:
    raise NotImplementedError("fase 2")


def is_pure_nash(G: nx.Graph, s: dict) -> bool:
    raise NotImplementedError("fase 2")


def best_response_dynamics(G: nx.Graph, s0: dict | None = None, seed: int | None = None):
    raise NotImplementedError("fase 2")


def fictitious_play(G: nx.Graph, iterazioni: int = 1000, seed: int | None = None):
    raise NotImplementedError("fase 2")


def regret_matching(G: nx.Graph, iterazioni: int = 1000, seed: int | None = None):
    raise NotImplementedError("fase 2")
