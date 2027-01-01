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
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.coalizionale import V_ARCHI, minimal_set_da_shapley, shapley_formula
from src.grafi import is_minimal
from src.matching import (assegna_capacita_infinita, assegna_capacita_limitata,
                          genera_istanza, social_welfare)


def leggi(nome):
    with (PROGETTO / "results" / nome).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def numero(valore, decimali=1):
    return f"{float(valore):.{decimali}f}"


def grafici(coalizionale, monte_carlo, capacita):
    """Figure vettoriali leggibili, ottenute solo dai risultati gia disponibili.

    Le etichette delle figure rimangono in inglese in entrambe le presentazioni.
    I file intermedi sono in build/: la compilazione li rigenera dai CSV.
    """
    destinazione = QUI / "build" / "figure_discussione"
    destinazione.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
        "font.size": 14, "axes.labelsize": 14, "axes.titlesize": 15,
        "xtick.labelsize": 13, "ytick.labelsize": 13, "legend.fontsize": 12,
        "axes.spines.top": False, "axes.spines.right": False,
        "pdf.fonttype": 42,
    })

    # Errore assoluto medio: 20 nodi della traccia, media su 10 seed MC.
    fig, ax = plt.subplots(figsize=(5.5, 3.0), layout="constrained")
    colori = ["#2b6cb0", "#db7c21", "#218c74"]
    for nome, etichetta, colore in zip(
        ["v_copertura", "v_archi", "v_protetti"],
        [r"$v_{cov}$", r"$v_{edges}$", r"$v_{prot}$"], colori
    ):
        righe = [r for r in monte_carlo if r["funzione"] == nome]
        x = np.array([int(r["campioni"]) for r in righe])
        y = np.array([float(r["errore_medio"]) for r in righe])
        assert len(righe) == 7 and np.all(y > 0)
        ax.loglog(x, y, "o-", color=colore, linewidth=1.9, markersize=4, label=etichetta)
    riferimento = next(r for r in monte_carlo if r["funzione"] == "v_archi" and int(r["campioni"]) == 10)
    ax.loglog(x, float(riferimento["errore_medio"]) * np.sqrt(10 / x), "--", color="#444444",
              linewidth=1.3, label=r"$\propto N^{-1/2}$")
    ax.set(xlabel="Monte Carlo samples N", ylabel="Mean absolute error",
           xlim=(8, 14000), ylim=(0.001, 0.7))
    ax.legend(loc="upper right", frameon=False, fontsize=11)
    ax.grid(which="major", alpha=0.22)
    fig.savefig(destinazione / "monte_carlo.pdf")
    plt.close(fig)

    # Tre metodi su tutte le quattro reti: barre a base zero, valori espliciti.
    grafi = list(dict.fromkeys(r["grafo"] for r in coalizionale))
    assert len(grafi) == 4
    fig, ax = plt.subplots(figsize=(8.8, 3.45), layout="constrained")
    metodi = [("BRD", "BRD", "#4c78a8"),
              ("Fictitious Play", "FP (with inertia)", "#8b63ac"),
              ("Shapley v_archi (formula)", r"Shapley $v_{edges}$", "#218c74")]
    y = np.arange(4)
    for k, (metodo, etichetta, colore) in enumerate(metodi):
        valori = [float(next(r for r in coalizionale
                             if r["grafo"] == g and r["metodo"] == metodo)["dim_media"])
                  for g in grafi]
        barre = ax.barh(y + (k - 1) * 0.27, valori, height=0.22,
                        color=colore, label=etichetta, zorder=3)
        ax.bar_label(barre, labels=[f"{v:.1f}" for v in valori], padding=4, fontsize=12)
    ax.set_yticks(y, ["Assignment (n=20)", "Regular (n=100)",
                      "Erdős–Rényi (n=100)", "Barabási–Albert (n=100)"])
    ax.invert_yaxis()
    ax.set(xlabel="Selected nodes |S|", xlim=(0, 72))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, frameon=False)
    ax.grid(axis="x", alpha=0.22, zorder=0)
    fig.savefig(destinazione / "confronto.pdf")
    plt.close(fig)

    # r e un obiettivo di scorta: gli articoli effettivi vengono arrotondati
    # con c_k=ceil(r*|S|/5), come in esperimenti.welfare_e_capacita.
    fig, ax = plt.subplots(figsize=(6.3, 3.6), layout="constrained")
    x = np.array([float(r["rapporto"]) for r in capacita])
    ottimo = np.array([float(r["ottimo_%"]) for r in capacita])
    greedy = np.array([float(r["greedy_%"]) for r in capacita])
    assert np.all(greedy <= ottimo + 1e-9) and np.all(ottimo <= 100 + 1e-9)
    ax.plot(x, ottimo, "o-", label="Planner (optimal)", color="#2b6cb0", linewidth=2)
    ax.plot(x, greedy, "s--", label="Greedy (random order)", color="#db7c21", linewidth=1.8)
    for rapporto in [1.0, 1.5]:
        idx = list(x).index(rapporto)
        ax.annotate(f"{ottimo[idx]:.0f}%", (x[idx], ottimo[idx]), xytext=(-3, 9),
                    textcoords="offset points", ha="right", fontsize=14, fontweight="bold")
    ax.set(xlabel="Target stock per player (r)", ylabel="Welfare (% of unlimited)",
           xlim=(0.05, 1.57), ylim=(0, 103))
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks([0.1, 0.5, 1.0, 1.5])
    ax.legend(loc="upper left", frameon=False)
    ax.grid(alpha=0.22)
    fig.savefig(destinazione / "capacita.pdf")
    plt.close(fig)
    print("Tre grafici PDF rigenerati dai CSV: Monte Carlo, confronto, capacita.")


def prepara():
    strategico = leggi("strategico_confronto.csv")
    coalizionale = leggi("coalizionale_confronto.csv")
    traccia = leggi("matching_traccia.csv")
    vendor = leggi("matching_traccia_vendor.csv")
    monte_carlo = leggi("coalizionale_monte_carlo.csv")
    capacita = leggi("matching_capacita.csv")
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
        "WelfarePari": numero(next(r["ottimo_%"] for r in capacita if float(r["rapporto"]) == 1), 0),
        "WelfareExtra": numero(next(r["ottimo_%"] for r in capacita if float(r["rapporto"]) == 1.5), 0),
        "UnmatchedBudget": numero(float(capacita[0]["unmatched_budget_%"]), 0),
    }
    destinazione = QUI / "build" / "discussione_dati.tex"
    destinazione.parent.mkdir(exist_ok=True)
    destinazione.write_text("% Generato da dati_discussione.py. Fonti: progetto/results/*.csv\n" +
                           "\n".join("\\newcommand{\\" + k + "}{" + v + "}" for k, v in comandi.items()) + "\n", encoding="utf-8")
    print(f"Dati verificati: 240 convergenze; welfare {winf:.2f} / {wlim:.2f}; esempio a stella corretto.")
    grafici(coalizionale, monte_carlo, capacita)


if __name__ == "__main__":
    prepara()
