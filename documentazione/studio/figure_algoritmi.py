"""Figure, tabelle e controlli di Slide_algoritmi.tex: i tre algoritmi su tre nodi in fila.

    ../../progetto/.venv/Scripts/python figure_algoritmi.py      (lo lancia compila.sh)

Le partite sono vere: ogni tabella rifà l'algoritmo annotando i conti e controlla di
ottenere la stessa storia della funzione di progetto/src/strategico.py.
"""
import random
from collections import Counter

import matplotlib.pyplot as plt
import networkx as nx

from comune import ARANCIO, BLU, ROSSO, VERDE, controlla, salva
from figure_strategico import elenco, ferma, ferma_brd, num, tabella
from src import strategico as st
from src.grafi import is_minimal

FILA = nx.path_graph(["A", "B", "C"])
COPPIA = nx.path_graph(["A", "B"])
SEED_BRD, SEED_BRD2, SEED_FP, SEED_RM = 5, 0, 0, 200
C, MU = st.C, 5.0


def fila(ax, S, titolo=None, col="black", G=FILA, segna=()):
    """I nodi in fila: rosso = guardia, strada tratteggiata arancione = scoperta."""
    x = {n: k for k, n in enumerate(G)}
    for u, v in G.edges:
        buio = u not in S and v not in S
        ax.plot([x[u], x[v]], [0, 0], color=ARANCIO if buio else VERDE, lw=4, ls=(0, (1.6, 1)) if buio else "-", zorder=1)
    for n in G:
        if n in segna:
            ax.scatter(x[n], 0, s=1500, facecolors="none", edgecolors=BLU, linewidths=3, zorder=2)
        ax.scatter(x[n], 0, s=850, c=ROSSO if n in S else "white", edgecolors="black", linewidths=1.5, zorder=3)
        ax.text(x[n], -0.01, n, ha="center", va="center", fontsize=15, fontweight="bold", color="white" if n in S else "black", zorder=4)
    ax.set_xlim(-0.45, len(x) - 0.55), ax.set_ylim(-0.42, 0.42), ax.axis("off")
    if titolo:
        ax.set_title(titolo, color=col, fontsize=12)


def film(nome, quadri, colonne, larghezza=3.3, **k):
    f, a = plt.subplots(1, colonne, figsize=(larghezza * colonne, 1.55))
    for ax, (S, titolo, segna) in zip(a, quadri):
        fila(ax, S, titolo, segna=segna, **k)
    salva(nome)


def mosse_brd(seed):
    """(giro, nodo, vicini fuori, prima, dopo, guardie dopo) per ogni turno di ogni giro, anche l'ultimo a vuoto."""
    vera = st.best_response_dynamics(FILA, seed=seed)
    rng, nodi, s, righe, storia = random.Random(seed), list(FILA), dict.fromkeys(FILA, 0), [], [frozenset()]
    for giro in range(1, vera.iterazioni + 2):
        rng.shuffle(nodi)
        for i in nodi:
            fuori, prima = st._vicini_a_zero(FILA, s, i), s[i]
            s[i] = st.best_response(FILA, s, i)
            righe.append((giro, i, fuori, prima, s[i], st.insieme_da_profilo(s)))
        storia.append(st.insieme_da_profilo(s))
    assert storia[:-1] == vera.storia and storia[-1] == storia[-2] and vera.convergenza
    return righe, vera


AZIONE = {(0, 1): r"\textbf{entra}", (1, 0): r"\textbf{esce}", (0, 0): "resta fuori", (1, 1): "resta dentro"}


def ferma_insieme(s, resta, motivo):
    """FP e RM: ci si ferma se è un equilibrio e se il passato conferma ogni nodo (`resta`)."""
    vuole = [i for i in FILA if st.best_response(FILA, s, i) != s[i]]
    if vuole:
        return ferma(False, f"non è un equilibrio, al nodo {elenco(vuole)} converrebbe {'uscire' if s[vuole[0]] else 'entrare'}")
    if not all(resta.values()):
        return ferma(False, f"è un equilibrio, ma il passato può ancora far cambiare {elenco(i for i in FILA if not resta[i])}")
    return ferma(True, "è un equilibrio e, " + motivo)


def passi_brd():
    for nome, seed in (("algo_brd", SEED_BRD), ("algo_brd2", SEED_BRD2)):
        mosse, _ = mosse_brd(seed)
        righe = []
        for k, (giro, i, fuori, prima, dopo, S) in enumerate(mosse):
            if k and mosse[k - 1][0] != giro:
                righe += [ferma_brd([m[1] for m in mosse if m[0] == giro - 1 and m[3] != m[4]]), None]
            righe.append((giro, i, fuori, num(-st.C), num(-st.ALFA * fuori), AZIONE[prima, dopo], ", ".join(sorted(S)) or "nessuno"))
        righe.append(ferma_brd([m[1] for m in mosse if m[0] == giro and m[3] != m[4]]))
        tabella(nome, "ccccclc", ["giro", "tocca a", "vicini fuori", "se è dentro", "se è fuori", "che cosa fa", "guardie"], righe)
    testo = {(0, 1): "entra", (1, 0): "esce", (0, 0): "resta fuori", (1, 1): "resta dentro"}
    for nome, seed in (("algo_film_brd", SEED_BRD), ("algo_film_brd2", SEED_BRD2)):
        mosse, _ = mosse_brd(seed)
        if seed == SEED_BRD:
            mosse = mosse[:3] + [m for m in mosse[3:] if m[3] != m[4]]
        film(nome, [((), "partenza", ())] + [(S, f"giro {g}: {i} {testo[p, d]}", (i,)) for g, i, _, p, d, S in mosse[:4 if seed == SEED_BRD else 3]],
             5 if seed == SEED_BRD else 4)


def passi_fp():
    vera = st.fictitious_play(FILA, seed=SEED_FP)
    rng, s = random.Random(SEED_FP), dict.fromkeys(FILA, 0)
    volte, righe, storia = dict(s), [], [frozenset()]
    for t in range(1, vera.iterazioni + 1):
        if t > 1:
            righe.append(None)
        perdita = {i: sum(1 - volte[j] / t for j in FILA[i]) for i in FILA}
        nuovo = {}
        for i in FILA:
            dado = rng.random()
            vuole = 1 if perdita[i] > C else 0 if perdita[i] < C else s[i]
            nuovo[i] = s[i] if dado < 0.5 else vuole
            segno = "$>$" if perdita[i] > C else "$<$" if perdita[i] < C else "$=$"
            vicini = ", ".join(f"{j} {volte[j]} su {t}" for j in FILA[i])
            idea = {"$>$": "stare dentro", "$<$": "stare fuori", "$=$": "pari: non cambio"}[segno]
            righe.append((t, i, vicini, f"{num(perdita[i])} {segno} {num(C)}", idea,
                          "testa: fermo" if dado < 0.5 else "croce: libero", AZIONE[s[i], nuovo[i]]))
        s = nuovo
        volte = {i: volte[i] + s[i] for i in FILA}
        storia.append(st.insieme_da_profilo(s))
        attesa = {i: sum(1 - volte[j] / (t + 1) for j in FILA[i]) for i in FILA}
        righe.append(ferma_insieme(s, {i: attesa[i] > C if s[i] else attesa[i] < C for i in FILA},
                                   "anche secondo il quaderno aggiornato, a tutti conviene restare dove sono"))
        assert ("? Sì" in righe[-1]) == (t == vera.iterazioni)
    assert storia == vera.storia and vera.convergenza
    tabella("algo_fp", "ccllllll"[:7], ["turno", "nodo", "il suo quaderno", "multa attesa", "vorrebbe", "moneta", "che cosa fa"], righe)
    film("algo_film_fp", [(S, "partenza" if k == 0 else f"dopo il turno {k}", ()) for k, S in enumerate(storia)], len(storia))


def passi_rm():
    vera = st.regret_matching(FILA, seed=SEED_RM)
    assert vera.extra["mu"] == MU
    rng, s = random.Random(SEED_RM), dict.fromkeys(FILA, 0)
    D, righe, storia = {i: [0.0, 0.0] for i in FILA}, [], [frozenset()]
    for t in range(1, vera.iterazioni + 1):
        if t > 1:
            righe.append(None)
        nuovo = {}
        for i in FILA:
            k = s[i]
            d = st.payoff_azione(FILA, s, i, 1 - k) - st.payoff_azione(FILA, s, i, k)
            prima = D[i][k]
            D[i][k] += d
            p, dado = max(D[i][k], 0) / (MU * t), rng.random()
            nuovo[i] = 1 - k if dado < p else k
            somma = f"{num(prima)} {'+' if d >= 0 else '$-$'} {num(abs(d))} = {num(D[i][k])}"
            righe.append((t, i, "dentro" if k else "fuori", somma, f"{100 * p:.0f}\\%", AZIONE[k, nuovo[i]]))
        s = nuovo
        storia.append(st.insieme_da_profilo(s))
        # il controllo arriva all'inizio del turno dopo, con i rimpianti già aggiornati
        dopo = {i: D[i][s[i]] + st.payoff_azione(FILA, s, i, 1 - s[i]) - st.payoff_azione(FILA, s, i, s[i]) for i in FILA}
        righe.append(ferma_insieme(s, {i: dopo[i] <= 0 for i in FILA}, "rifatti i conti, nessuno è pentito di dove sta"))
        assert ("? Sì" in righe[-1]) == (t == vera.iterazioni)
    assert storia == vera.storia and vera.convergenza
    tabella("algo_rm", "ccclcl", ["turno", "nodo", "sta", "rimpianto per dove sta", "probabilità di cambiare", "che cosa fa"], righe)
    film("algo_film_rm", [(S, "partenza" if k == 0 else f"dopo il turno {k}", ()) for k, S in enumerate(storia)], len(storia))


def figure():
    f, ax = plt.subplots(figsize=(4.6, 1.5))
    fila(ax, ())
    salva("algo_rete")

    # quattro situazioni: due equilibri e due no (cerchiato chi vorrebbe cambiare)
    f, a = plt.subplots(1, 4, figsize=(14, 1.6))
    for ax, S in zip(a, ({"B"}, {"A", "C"}, {"A", "B"}, {"A"})):
        s = st.profilo_da_insieme(FILA, S)
        ok = st.is_pure_nash(FILA, s)
        assert ok == is_minimal(FILA, S)
        fila(ax, S, "equilibrio" if ok else "non è un equilibrio", VERDE if ok else ROSSO,
             segna=[i for i in FILA if st.best_response(FILA, s, i) != s[i]])
    salva("algo_situazioni")
    assert sorted(map(sorted, st.tutti_i_pne(FILA))) == [["A", "C"], ["B"]]

    # due nodi gemelli: il Fictitious Play senza e con la moneta
    f, a = plt.subplots(1, 2, figsize=(10, 2.5), sharey=True)
    assert not st.fictitious_play(COPPIA, inerzia=0).convergenza
    for ax, inerzia, titolo in ((a[0], 0, "senza moneta: non si ferma"), (a[1], 0.5, "con la moneta: si ferma")):
        r = st.fictitious_play(COPPIA, seed=0, inerzia=inerzia, iterazioni=10_000 if inerzia else 16)
        n = [len(S) for S in r.storia]
        assert r.convergenza == bool(inerzia) and (inerzia or set(n) == {0, 2})
        ax.plot(n, color=VERDE if inerzia else ROSSO, marker="o", lw=2)
        ax.set_title(titolo), ax.set_xlabel("turno"), ax.set_xlim(-0.6, 16.6), ax.set_yticks([0, 1, 2]), ax.set_xticks(range(0, 17, 2)), ax.set_ylim(-0.2, 2.2)
        ax.spines[["top", "right"]].set_visible(False)
    a[0].set_ylabel("guardie")
    salva("algo_moneta")

    # la stessa storia, tre velocità
    f, a = plt.subplots(3, 4, figsize=(13, 4.6))
    for riga, nome, colore, r in ((a[0], "BRD", BLU, st.best_response_dynamics(FILA, seed=SEED_BRD)),
                                  (a[1], "Fictitious Play", VERDE, st.fictitious_play(FILA, seed=SEED_FP)),
                                  (a[2], "Regret Matching", ARANCIO, st.regret_matching(FILA, seed=SEED_RM))):
        for k, ax in enumerate(riga):
            if k < len(r.storia):
                fila(ax, r.storia[k], "partenza" if k == 0 else f"{'giro' if nome == 'BRD' else 'turno'} {k}")
            else:
                ax.axis("off")
        riga[0].text(-0.75, 0, nome, ha="right", va="center", fontsize=14, fontweight="bold", color=colore)
    f.subplots_adjust(hspace=0.45)
    salva("algo_stessa_storia")

    # 1000 partite a testa
    righe = []
    for nome, alg in (("BRD", st.best_response_dynamics), ("Fictitious Play", st.fictitious_play), ("Regret Matching", st.regret_matching)):
        R = [alg(FILA, seed=x) for x in range(1000)]
        assert all(r.convergenza for r in R)
        conta = Counter(len(r.insieme) for r in R)
        righe.append((nome, num(round(sum(r.iterazioni for r in R) / 1000, 1)), f"{conta[1] / 10:.0f}\\%", f"{conta[2] / 10:.0f}\\%"))
    tabella("algo_mille", "lccc", ["", "giri o turni (media)", "finisce con 1 guardia (B)", "finisce con 2 guardie (A e C)"], righe)


if __name__ == "__main__":
    controlla("Slide_algoritmi.tex", st)
    passi_brd(), passi_fp(), passi_rm()
    figure()
