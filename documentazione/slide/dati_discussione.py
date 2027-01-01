"""Prepara i numeri della presentazione alternativa dai CSV del progetto.

Non rigenera gli esperimenti e non modifica i risultati esistenti. Controlla
anche gli esempi didattici con le funzioni vere di src/. Eseguire con il Python
dell'ambiente progetto/.venv, oppure usare compila_discussione.ps1.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
PROGETTO = QUI.parents[1] / "progetto"
sys.path.insert(0, str(PROGETTO))

import networkx as nx

from src.coalizionale import V_ARCHI, minimal_set_da_shapley, shapley_formula
from src.grafi import is_minimal
from src.matching import (assegna_capacita_infinita, assegna_capacita_limitata,
                          genera_istanza, social_welfare)


def leggi(nome):
    with (PROGETTO / "results" / nome).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def numero(valore, decimali=1):
    return f"{float(valore):.{decimali}f}"


def prepara():
    strategico = leggi("strategico_confronto.csv")
    coalizionale = leggi("coalizionale_confronto.csv")
    traccia = leggi("matching_traccia.csv")
    vendor = leggi("matching_traccia_vendor.csv")
    assert sum(int(r["convergenze"]) for r in strategico) == 240
    assert all(int(r["convergenze"]) == int(r["minimali"]) == 20 for r in strategico)

    # L'esempio a stella mostra due cover minimali di dimensioni diverse.
    G = nx.star_graph(3)
    assert is_minimal(G, {0}) and is_minimal(G, {1, 2, 3})
    phi = shapley_formula(G, V_ARCHI)
    assert phi == {0: 1.5, 1: 0.5, 2: 0.5, 3: 0.5}
    assert minimal_set_da_shapley(G, phi) == {0}

    # Riproduce l'esempio dei vendor dai giocatori, ordinati, del CSV originale.
    ist = genera_istanza([int(r["giocatore"]) for r in traccia], len(vendor), seed=0)
    assert all(ist.budget[int(r["giocatore"])] == int(r["budget"]) for r in traccia)
    assert tuple(int(r["prezzo"]) for r in vendor) == ist.prezzo
    assert tuple(int(r["livello"]) for r in vendor) == ist.livello
    inf = assegna_capacita_infinita(ist)
    lim = assegna_capacita_limitata(ist.con_capacita([2] * len(vendor)))
    winf, wlim = social_welfare(ist, inf), social_welfare(ist, lim)
    assert abs(winf - sum(float(r["utility_caso_1"]) for r in traccia)) < 1e-9
    assert abs(wlim - sum(float(r["utility_caso_2"]) for r in traccia)) < 1e-9

    ba = [r for r in strategico if r["grafo"].startswith("Barab")]
    ordine = ["BRD", "Fictitious Play", "Regret Matching"]
    ba = [next(r for r in ba if r["algoritmo"] == a) for a in ordine]
    righe_ba = [f"{r['algoritmo']} & {numero(r['dim_media'])} & {numero(r['ms_medi'])}" + r"\\" for r in ba]
    etichette = [r"\T{Traccia}{Assignment}", r"\T{Regolare}{Regular}", r"Erd\H{o}s--R\'enyi", r"Barab\'asi--Albert"]
    grafi = list(dict.fromkeys(r["grafo"] for r in strategico))
    righe_confronto = []
    for etichetta, grafo in zip(etichette, grafi):
        s = {r["algoritmo"]: r for r in strategico if r["grafo"] == grafo}
        c = next(r for r in coalizionale if r["grafo"] == grafo and r["metodo"] == "Shapley v_archi (formula)")
        righe_confronto.append(f"{etichetta} & {numero(c['dim_media'])} & {numero(s['Fictitious Play']['dim_media'])} & {numero(s['BRD']['dim_media'])}" + r"\\")
    riduzione = 100 * (float(ba[0]["dim_media"]) - float(ba[1]["dim_media"])) / float(ba[0]["dim_media"])
    comandi = {
        "RigheBA": "\n".join(righe_ba),
        "RigheConfronto": "\n".join(righe_confronto),
        "RiduzioneBA": numero(riduzione),
        "WelfareLibero": numero(winf, 2),
        "WelfareLimitato": numero(wlim, 2),
        "AbbinatiLiberi": str(sum(k is not None for k in inf.values())),
        "AbbinatiLimitati": str(sum(k is not None for k in lim.values())),
        "GiocatoriTraccia": str(len(traccia)),
        "VendorTraccia": str(len(vendor)),
    }
    destinazione = QUI / "build" / "discussione_dati.tex"
    destinazione.parent.mkdir(exist_ok=True)
    destinazione.write_text("% Generato da dati_discussione.py. Fonti: progetto/results/*.csv\n" +
                           "\n".join("\\newcommand{\\" + k + "}{" + v + "}" for k, v in comandi.items()) + "\n", encoding="utf-8")
    print(f"Dati verificati: 240 convergenze; welfare {winf:.2f} / {wlim:.2f}; esempio a stella corretto.")


if __name__ == "__main__":
    prepara()
