"""Figure e controlli delle slide di studio su strategico.py (Slide_strategico.tex).

    ../../progetto/.venv/Scripts/python figure_strategico.py      (lo lancia compila.sh)

Le figure usano le vere funzioni di progetto/src/strategico.py; il confronto finale
legge progetto/results/strategico_confronto.csv.
"""
import csv
import random

import matplotlib.pyplot as plt

from comune import ARANCIO, BLU, CITTA, POS, QUI, ROSSO, VERDE, citta, controlla, salva
from src import strategico as st
from src.grafi import grafo_traccia

SEED_BRD, SEED_RM = 6, 5


def mosse_brd():
    """Le mosse della BRD una per una, rifatte con la vera best_response e lo stesso seed.

    Restituisce (giro, nodo, azione prima, azione dopo, profilo dopo) e controlla che il
    profilo alla fine di ogni giro sia quello della vera best_response_dynamics.
    """
    vera = st.best_response_dynamics(CITTA, seed=SEED_BRD)
    rng, nodi, s, film = random.Random(SEED_BRD), list(CITTA), {i: 0 for i in CITTA}, []
    for giro in range(1, vera.iterazioni + 1):
        rng.shuffle(nodi)
        for i in nodi:
            prima, s[i] = s[i], st.best_response(CITTA, s, i)
            film.append((giro, i, prima, s[i], dict(s)))
        assert st.insieme_da_profilo(s) == vera.storia[giro]
    return film, vera


def figura_payoff(ax, c, titolo):
    """Restare fuori contro entrare, al variare delle strade scoperte."""
    k = range(5)
    ax.bar(k, [-st.ALFA * x for x in k], width=0.55, color=ARANCIO, label="resto fuori")
    ax.axhline(-c, color=ROSSO, lw=2.5, label=f"entro: −{c}".replace(".", ","))
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xlabel("vicini rimasti fuori"), ax.set_ylabel("payoff"), ax.set_title(titolo)
    ax.set_xticks(k), ax.set_ylim(-4.3, 0.4), ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.legend(loc="lower left", frameon=False)


def figure():
    # C e ALFA
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    figura_payoff(ax, st.C, "c = 0,5 e α = 1")
    salva("strat_payoff")

    # il vincolo 0 < c < alfa
    f, a = plt.subplots(1, 2, figsize=(9, 3.1))
    figura_payoff(a[0], 0.5, "c = 0,5: con 1 vicino fuori conviene entrare")
    figura_payoff(a[1], 1.5, "c = 1,5: con 1 vicino fuori conviene restare fuori")
    f.tight_layout()
    salva("strat_vincolo")

    # un profilo: ogni nodo con la sua azione
    S = {"Piazza"}
    s = st.profilo_da_insieme(CITTA, S)
    f, ax = plt.subplots(figsize=(4.6, 3.7))
    citta(ax, S)
    for n, (x, y) in POS.items():
        ax.text(x, y, s[n], ha="center", va="center", fontsize=13, fontweight="bold", color="white" if s[n] else "black", zorder=5)
    salva("strat_profilo")

    # i payoff di tutti in quel profilo
    f, ax = plt.subplots(figsize=(4.6, 3.7))
    citta(ax, S)
    for n, (x, y) in POS.items():
        ax.text(x, y + 0.27, f"{st.payoff(CITTA, s, n) + 0:.1f}".replace("-", "−").replace(".", ","), ha="center", va="bottom", fontsize=12, fontweight="bold", color=BLU, bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
    ax.set_ylim(-1.15, 2.75)
    salva("strat_payoff_citta")

    # best response: i due casi
    f, a = plt.subplots(1, 2, figsize=(8.2, 3.3))
    citta(a[0], S, evidenzia=["Mulino"])
    a[0].set_title("Mulino: il Forno è fuori → 1", fontweight="bold")
    citta(a[1], {"Piazza", "Forno"}, evidenzia=["Mulino"])
    a[1].set_title("Mulino: vicini tutti dentro → 0", fontweight="bold")
    assert st.best_response(CITTA, s, "Mulino") == 1
    assert st.best_response(CITTA, st.profilo_da_insieme(CITTA, {"Piazza", "Forno"}), "Mulino") == 0
    salva("strat_best_response")

    # is_pure_nash: chi vorrebbe cambiare è cerchiato
    f, a = plt.subplots(1, 3, figsize=(11.4, 3.3))
    for ax, S in zip(a, ({"Piazza", "Porto"}, set(CITTA), {"Piazza", "Forno", "Porto"})):
        s = st.profilo_da_insieme(CITTA, S)
        ok = st.is_pure_nash(CITTA, s)
        citta(ax, S, str(ok), VERDE if ok else ROSSO, [i for i in CITTA if st.best_response(CITTA, s, i) != s[i]])
    salva("strat_pne")

    # tutti i PNE della cittadina
    pne = sorted(st.tutti_i_pne(CITTA), key=lambda S: (len(S), sorted(S)))
    assert len(pne) == 5
    f, a = plt.subplots(1, 5, figsize=(17, 3.1))
    for ax, S in zip(a, pne):
        citta(ax, S, f"{len(S)} guardie")
    salva("strat_tutti")

    # BRD: il primo giro, nodo per nodo
    film, vera = mosse_brd()
    f, a = plt.subplots(2, 4, figsize=(15, 6.6))
    fuori_figura = film[:6] + [m for m in film[6:] if m[2] != m[3]]
    assert len(fuori_figura) == 7
    citta(a[0, 0], (), "Partenza: tutti fuori")
    for ax, (giro, i, prima, dopo, s) in zip(a.flat[1:], fuori_figura):
        testo = {(0, 1): "entra", (0, 0): "resta fuori", (1, 0): "esce", (1, 1): "resta dentro"}[prima, dopo]
        citta(ax, st.insieme_da_profilo(s), f"Giro {giro}: {i} {testo}", evidenzia=[i])
    salva("strat_brd")

    # il potenziale sale a ogni mossa della BRD
    phi = [st.potenziale(CITTA, {i: 0 for i in CITTA})]
    nomi = ["inizio"]
    for _, i, prima, dopo, s in film:
        if prima != dopo:
            phi.append(st.potenziale(CITTA, s))
            nomi.append(f"{i}\n{'entra' if dopo else 'esce'}")
    assert all(y - x >= 0.5 for x, y in zip(phi, phi[1:]))
    f, ax = plt.subplots(figsize=(5.4, 3.5))
    ax.plot(phi, color=BLU, marker="o", lw=2.5)
    for x, y in enumerate(phi):
        ax.text(x - 0.08, y + 0.25, f"{y:g}".replace("-", "−").replace(".", ","), ha="right", color=BLU, fontweight="bold")
    ax.set_xticks(range(len(nomi)), nomi, fontsize=9.5), ax.set_ylabel("potenziale Φ")
    ax.set_xlim(-0.6, len(phi) - 0.7), ax.set_ylim(min(phi) - 0.6, max(phi) + 1)
    ax.spines[["top", "right"]].set_visible(False)
    salva("strat_potenziale")

    # Fictitious Play senza e con inerzia, sulla rete della traccia
    T = grafo_traccia()
    f, a = plt.subplots(1, 2, figsize=(9.4, 2.9), sharey=True)
    for ax, inerzia, titolo in ((a[0], 0.0, "senza inerzia: non si ferma"), (a[1], 0.5, "con inerzia: si ferma")):
        r = st.fictitious_play(T, seed=0, inerzia=inerzia, iterazioni=10_000 if inerzia else 24)
        assert r.convergito == bool(inerzia)
        ax.plot([len(S) for S in r.storia], color=VERDE if inerzia else ROSSO, marker="o", ms=4, lw=2)
        ax.set_title(titolo), ax.set_xlabel("turno"), ax.set_xlim(-0.8, 24.8), ax.spines[["top", "right"]].set_visible(False)
    a[0].set_ylabel("guardie (su 20 nodi)")
    salva("strat_inerzia")

    # Regret Matching: il rimpianto di ogni nodo per l'azione che sta giocando.
    # Fermando la stessa esecuzione (stesso seed) dopo t turni si leggono i rimpianti al turno t.
    r = st.regret_matching(CITTA, seed=SEED_RM)
    n = r.iterazioni + 1
    curve = {i: [] for i in CITTA}
    for t in range(1, n + 1):
        D = st.regret_matching(CITTA, iterazioni=t, seed=SEED_RM).extra["rimpianti"]
        for i in CITTA:
            curve[i].append(D[i][int(i in r.storia[t - 1])])
    assert r.convergito and all(c[-1] <= 0 for c in curve.values())
    f, a = plt.subplots(1, 2, figsize=(9.4, 3.0))
    a[0].plot(range(1, n + 1), [sum(max(c[t], 0) for c in curve.values()) for t in range(n)], color=ARANCIO, lw=2.5, marker="o", ms=4)
    a[0].set_title("rimpianto positivo, sommato su tutti"), a[0].set_xlabel("turno")
    a[1].plot(range(1, n + 1), [len(S) for S in r.storia], color=BLU, lw=2.5, marker="o", ms=4)
    a[1].set_title("numero di guardie"), a[1].set_xlabel("turno"), a[1].set_ylim(-0.3, 6.3)
    for ax in a:
        ax.spines[["top", "right"]].set_visible(False)
    salva("strat_rimpianto")

    # confronto: dai risultati degli esperimenti
    with open(QUI.parents[1] / "progetto" / "results" / "strategico_confronto.csv", encoding="utf-8") as file:
        dati = list(csv.DictReader(file))
    grafi = list(dict.fromkeys(d["grafo"] for d in dati))
    nomi = ["Traccia", "Regolare", "Erdős-Rényi", "Barabási-Albert"]
    f, a = plt.subplots(1, 2, figsize=(11, 3.3))
    for k, (alg, colore) in enumerate((("BRD", BLU), ("Fictitious Play", VERDE), ("Regret Matching", ARANCIO))):
        for ax, campo in zip(a, ("dim_media", "iter_media")):
            valori = [float(d[campo]) for x in grafi for d in dati if d["grafo"] == x and d["algoritmo"] == alg]
            barre = ax.bar([x + (k - 1) * 0.27 for x in range(4)], valori, width=0.25, color=colore, label=alg)
            ax.bar_label(barre, [f"{v:.1f}".replace(".", ",") if v < 100 else f"{v:.0f}" for v in valori], fontsize=7.5)
    a[0].set_title("guardie (media): meno è meglio"), a[1].set_title("iterazioni (media, scala logaritmica)")
    a[1].set_yscale("log")
    for ax in a:
        ax.set_xticks(range(4), nomi, fontsize=9.5), ax.spines[["top", "right"]].set_visible(False)
    a[1].legend(frameon=False, fontsize=9, loc="upper left")
    a[1].set_ylim(1, 6000)
    f.tight_layout()
    salva("strat_confronto")


if __name__ == "__main__":
    controlla("Slide_strategico.tex", st)
    figure()
