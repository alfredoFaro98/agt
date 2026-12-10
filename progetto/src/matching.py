"""Punto 3 della traccia: assegnare i nodi del minimal set ai vendor (fase 4, 2-8/1).

Dati (interi casuali, con seed): budget di ogni giocatore in [1, 100];
per ogni vendor un prezzo in [1, 100] e un security level in [1, 10].
Un vendor con prezzo maggiore del budget è incompatibile con quel giocatore.
La utility combina prezzo rispetto al budget e security level; l'obiettivo è
massimizzare il social welfare (somma delle utility). Alcuni giocatori possono
restare unmatched.

Da fare in fase 4:
    genera_istanza(giocatori, n_vendor, seed)   budget, prezzi, livelli, capacità
    utility(budget, prezzo, livello)
    assegna_capacita_infinita(istanza)          caso 1
    assegna_capacita_limitata(istanza)          caso 2
    social_welfare(istanza, assegnazione)
"""
from __future__ import annotations


def genera_istanza(giocatori, n_vendor: int, seed: int | None = None):
    raise NotImplementedError("fase 4")


def utility(budget: int, prezzo: int, livello: int) -> float:
    raise NotImplementedError("fase 4")


def assegna_capacita_infinita(istanza) -> dict:
    raise NotImplementedError("fase 4")


def assegna_capacita_limitata(istanza) -> dict:
    raise NotImplementedError("fase 4")


def social_welfare(istanza, assegnazione: dict) -> float:
    raise NotImplementedError("fase 4")
