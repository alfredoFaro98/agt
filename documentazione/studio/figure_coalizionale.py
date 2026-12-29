"""Figure, tabelle e controlli delle slide di studio su coalizionale.py (Slide_coalizionale.tex).

    ../../progetto/.venv/Scripts/python figure_coalizionale.py      (lo lancia compila.sh)

Tre reti: TRE (A - B - C, i conti si fanno a mano), CINQUE (cinque nodi in fila, dove la potatura
toglie davvero un nodo) e la cittadina. Le tabelle coal_*.tex rifanno i conti annotando le
variabili e controllano di ottenere gli stessi numeri delle funzioni di progetto/src/coalizionale.py.
"""
import csv
import math
import random
from fractions import Fraction
from itertools import permutations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

from comune import (ARANCIO, BLU, CITTA, GRIGIO, POS, QUI, ROSSO, VERDE, citta, controlla, controlla_righe, elenco,
                    num, salva, tabella, tt)
from src import coalizionale as co
from src.grafi import is_minimal, is_security_set

TRE = nx.path_graph(["A", "B", "C"])
CINQUE = nx.path_graph(list("ABCDE"))
ORDINE = ["Piazza", "Mulino", "Porto", "Forno", "Ponte", "Scuola"]
SEED_MC = 1


def gruppo(C):
    return "$\\{$" + ", ".join(sorted(C)) + "$\\}$" if C else "$\\emptyset$"


def fraz(x):
    x = Fraction(x).limit_denominator(1000)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def vicino(a, b):
    return all(abs(a[i] - b[i]) < 1e-9 for i in b)


def tabelle():
    # lo Shapley value come media sui 6 ordini di arrivo, rete A - B - C, v_copertura
    righe, tot = [], dict.fromkeys("ABC", 0)
    for o in permutations("ABC"):
        m = co.V_COPERTURA.marginali(TRE, list(o))
        completa = next(i for i in o if m[i] == 1)
        for i in tot:
            tot[i] += int(m[i])
        righe.append((", ".join(o), rf"\textbf{{{completa}}}", *(int(m[i]) for i in "ABC")))
    assert vicino({i: t / 6 for i, t in tot.items()}, co.shapley_esatto(TRE, co.V_COPERTURA))
    righe += [None, ("somma", "", *(tot[i] for i in "ABC")),
              (r"\textbf{Shapley value} (diviso 6)", "", *(rf"$\mathbf{{{tot[i]}/6}}$" for i in "ABC"))]
    tabella("coal_ordini", "lcccc", ["ordine di arrivo", "chi completa", "A", "B", "C"], righe)

    # le tre funzioni lungo lo stesso ordine di arrivo, nella cittadina
    m = {v.nome: v.marginali(CITTA, ORDINE) for v in co.FUNZIONI.values()}
    dentro, scoperti, righe = set(), CITTA.number_of_edges(), []
    for i in ORDINE:
        nuovi = sum(1 for j in CITTA[i] if j not in dentro)
        prima, scoperti = scoperti, scoperti - nuovi
        dentro.add(i)
        c = m["v_copertura"][i]
        assert c == (prima > 0 and scoperti == 0) and m["v_archi"][i] == nuovi
        righe.append((i, nuovi, prima, scoperti, r"\textbf{1}" if c else 0))
    tabella("coal_copertura", "lcccc", [tt("i"), tt("nuovi"), tt("prima"), tt("scoperti") + " dopo", "contributo"], righe)

    mancanti, dentro, righe = dict(CITTA.degree), set(), []
    for i in ORDINE:
        se = int(mancanti[i] > 0)
        salvati = []
        for j in CITTA[i]:
            mancanti[j] -= 1
            if j not in dentro and mancanti[j] == 0:
                salvati.append(j)
        dentro.add(i)
        assert m["v_protetti"][i] == se + len(salvati)
        righe.append((i, "sì" if se else "no, era già protetto", ", ".join(salvati) or "nessuno", rf"\textbf{{{se + len(salvati)}}}"))
    assert sum(m["v_protetti"].values()) == len(CITTA)
    tabella("coal_protetti", "lllc", [tt("i"), "protegge se stesso?", "vicini a cui mancava solo lui", tt("guadagno")], righe)

    # le 8 maschere di A - B - C
    nodi = list(TRE)
    masc = np.arange(8, dtype=np.int64)
    valori = {v.nome: v.su_maschere(TRE, nodi, masc) for v in co.FUNZIONI.values()}
    righe = []
    for x in range(8):
        C = frozenset(nodi[k] for k in range(3) if x >> k & 1)
        for v in co.FUNZIONI.values():
            assert v(TRE, C) == valori[v.nome][x]
        righe.append((x, tt(f"{x:03b}"), gruppo(C), len(C), *(int(valori[n][x]) for n in ("v_archi", "v_copertura", "v_protetti"))))
    tabella("coal_maschere", "ccccccc", ["maschera", "in binario (C B A)", "gruppo", tt("dimensione"), "archi coperti",
                                        tt("v_copertura"), tt("v_protetti")], righe)

    # shapley_esatto per il nodo B: i 4 gruppi senza B
    v, righe, totale = co.V_COPERTURA, [], Fraction(0)
    for x in (0, 1, 4, 5):
        C = frozenset(nodi[k] for k in range(3) if x >> k & 1)
        s = len(C)
        peso = Fraction(math.factorial(s) * math.factorial(2 - s), 6)
        diff = int(v(TRE, C | {"B"}) - v(TRE, C))
        totale += peso * diff
        righe.append((x, gruppo(C), s, fraz(peso), f"{x | 2}\\enspace {gruppo(C | {'B'})}", int(v(TRE, C | {"B"})), int(v(TRE, C)), diff, fraz(peso * diff)))
    assert abs(float(totale) - co.shapley_esatto(TRE, v)["B"]) < 1e-12 and totale == Fraction(4, 6)
    tabella("coal_esatto", "cccclcccc", [tt("senza_i"), "gruppo", "nodi", tt("peso"), "con B", "voto con B", "voto senza", "differenza",
                                         "peso $\\cdot$ diff."], righe)

    # Monte Carlo, i primi 6 campioni sulla rete A - B - C
    rng, tot, righe = random.Random(SEED_MC), dict.fromkeys("ABC", 0.0), []
    for t in range(1, 7):
        o = list("ABC")
        rng.shuffle(o)
        m = v.marginali(TRE, o)
        for i in o:
            tot[i] += m[i]
        righe.append((t, ", ".join(o), next(i for i in o if m[i]), *(int(tot[i]) for i in "ABC"), num(tot["B"] / t)))
        assert vicino({i: tot[i] / t for i in tot}, co.shapley_monte_carlo(TRE, v, t, SEED_MC))
    tabella("coal_mc", "clccccc", ["campione", tt("ordine"), "completa", "tot.~A", "tot.~B", "tot.~C", "stima di B"], righe)
    tabella("coal_mc_tanti", "rccc", ["campioni", "A", "B", "C"],
            [(n, *(num(x) for x in co.shapley_monte_carlo(TRE, v, n, SEED_MC).values())) for n in (6, 100, 10_000)]
            + [None, ("esatto", *(num(x) for x in co.shapley_esatto(TRE, v).values()))])

    # minimal_set_da_shapley sulla fila di cinque
    phi = co.shapley_formula(CINQUE, co.V_ARCHI)
    pos = {i: k for k, i in enumerate(CINQUE)}
    S, scoperti, righe, film = set(), 4, [], []
    for i in sorted(CINQUE, key=lambda i: (-phi[i], pos[i])):
        if scoperti == 0:
            righe.append((i, num(phi[i]), "--", "0", r"\f{break}", gruppo(S)))
            break
        nuovi = sum(1 for j in CINQUE[i] if j not in S)
        if nuovi:
            S.add(i)
            scoperti -= nuovi
            film.append((i, set(S)))
        righe.append((i, num(phi[i]), nuovi, scoperti, r"\textbf{entra}" if nuovi else "saltato", gruppo(S)))
    tabella("coal_costruzione", "ccccll", [tt("i"), tt("phi[i]"), tt("nuovi"), tt("scoperti") + " dopo", "che cosa succede", tt("S")], righe)
    righe = []
    for i in sorted(S, key=lambda i: (phi[i], pos[i])):
        fuori = [j for j in CINQUE[i] if j not in S]
        if not fuori:
            S.discard(i)
            film.append((i, set(S)))
        righe.append((i, f"no: {elenco(fuori)} {'è' if len(fuori) == 1 else 'sono'} fuori" if fuori else "sì", "resta" if fuori else r"\textbf{esce}", gruppo(S)))
    assert S == co.minimal_set_da_shapley(CINQUE, phi) == {"B", "D"}
    tabella("coal_potatura", "clll", [tt("i"), "tutti i vicini in " + tt("S") + "?", "che cosa succede", tt("S")], righe)

    f, a = plt.subplots(1, 5, figsize=(13, 1.35))
    for ax, (tit, S) in zip(a, [("partenza", set())] + [(f"{i} {'entra' if k < 3 else 'esce'}", S) for k, (i, S) in enumerate(film)]):
        for u, w in CINQUE.edges:
            ok = u in S or w in S
            ax.plot([pos[u], pos[w]], [0, 0], color=VERDE if ok else ARANCIO, lw=3, ls="-" if ok else (0, (2, 1.2)), zorder=1)
        for n in CINQUE:
            ax.scatter(pos[n], 0, s=300, c=ROSSO if n in S else "white", edgecolors="black", zorder=3)
            ax.text(pos[n], 0, n, ha="center", va="center", fontweight="bold", fontsize=12, color="white" if n in S else "black", zorder=4)
        ax.set_title(tit, fontweight="bold", fontsize=14), ax.set_xlim(-0.5, 4.5), ax.set_ylim(-0.6, 0.6), ax.axis("off")
    assert len(film) == 4
    salva("coal_cinque")


def etichette(ax, testo, colore="black", size=11):
    for n, (x, y) in POS.items():
        ax.text(x, y, testo[n], ha="center", va="center", fontsize=size, fontweight="bold", color=colore, zorder=5)


def virgola(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def figure():
    # lo stesso gruppo visto dai tre voti
    f, a = plt.subplots(1, 3, figsize=(11.4, 3.7))
    for ax, S in zip(a, ({"Piazza"}, {"Piazza", "Porto"}, {"Piazza", "Porto", "Forno"})):
        voti = [int(v(CITTA, S)) for v in (co.V_COPERTURA, co.V_ARCHI, co.V_PROTETTI)]
        assert (voti == [1, 7, 6]) == is_security_set(CITTA, S)
        citta(ax, S)
        ax.set_title(f"v_copertura = {voti[0]}\nv_archi = {voti[1]} su 7\nv_protetti = {voti[2]} su 6", fontsize=12, fontweight="bold",
                     color=VERDE if voti[0] else "black")
    salva("coal_voti")

    # v_archi: ogni strada dà mezzo punto a ciascun estremo
    f, ax = plt.subplots(figsize=(4.8, 3.8))
    citta(ax, neutra=True)
    for u, w in CITTA.edges:
        (x0, y0), (x1, y1) = POS[u], POS[w]
        for t in (0.3, 0.7):
            ax.text(x0 + t * (x1 - x0), y0 + t * (y1 - y0), "½", ha="center", va="center", fontsize=12, color=BLU, fontweight="bold",
                    bbox=dict(fc="white", ec="none", pad=0.4), zorder=2)
    etichette(ax, {i: f"{x:g}" for i, x in co.shapley_formula(CITTA, co.V_ARCHI).items()}, BLU, 13)
    salva("coal_archi")

    # v_protetti: il punto messo in palio dal Mulino
    f, ax = plt.subplots(figsize=(4.8, 3.7))
    citta(ax, neutra=True, titolo="il punto messo in palio dal Mulino", evidenzia=["Mulino"])
    etichette(ax, {**dict.fromkeys(CITTA, ""), "Mulino": "2/3", "Piazza": "1/6", "Forno": "1/6"}, BLU)
    phi = co.shapley_formula(CITTA, co.V_PROTETTI)
    assert vicino(phi, co.shapley_esatto(CITTA, co.V_PROTETTI)) and abs(sum(phi.values()) - 6) < 1e-9
    assert virgola(phi["Piazza"]) == "1,47"
    salva("coal_quote")

    # Monte Carlo: la stima si avvicina al valore esatto
    N, v = 2000, co.V_COPERTURA
    esatto = co.shapley_esatto(CITTA, v)
    rng, somma, curve = random.Random(0), dict.fromkeys(CITTA, 0.0), {i: [] for i in CITTA}
    for t in range(1, N + 1):
        o = list(CITTA)
        rng.shuffle(o)
        for i, c in v.marginali(CITTA, o).items():
            somma[i] += c
            curve[i].append(somma[i] / t)
    assert vicino({i: c[-1] for i, c in curve.items()}, co.shapley_monte_carlo(CITTA, v, N, 0))
    with open(QUI.parents[1] / "progetto" / "results" / "coalizionale_monte_carlo.csv", encoding="utf-8") as file:
        dati = [d for d in csv.DictReader(file) if d["funzione"] == "v_copertura"]
    f, a = plt.subplots(1, 2, figsize=(10.4, 3.2))
    for i, col in (("Piazza", ROSSO), ("Porto", BLU), ("Ponte", VERDE)):
        a[0].plot(range(1, N + 1), curve[i], color=col, lw=1.8, label=i)
        a[0].axhline(esatto[i], color=col, ls="--", lw=1)
    a[0].set_xscale("log"), a[0].set_ylim(0, 0.6), a[0].legend(frameon=False), a[0].set_xlabel("campioni")
    a[0].set_title("cittadina: stima (linea) ed esatto (tratteggio)")
    n, e = [int(d["campioni"]) for d in dati], [float(d["errore_medio"]) for d in dati]
    a[1].loglog(n, e, color=BLU, marker="o", lw=2, label="errore medio")
    a[1].loglog(n, [e[0] * (n[0] / x) ** 0.5 for x in n], color=GRIGIO, ls="--", label="1/√N")
    a[1].legend(frameon=False), a[1].set_xlabel("campioni"), a[1].set_title("rete della traccia: errore della stima")
    for ax in a:
        ax.spines[["top", "right"]].set_visible(False)
    salva("coal_monte")

    # dalla classifica al minimal set, con i tre voti
    f, a = plt.subplots(1, 3, figsize=(11.4, 3.7))
    for ax, v in zip(a, co.FUNZIONI.values()):
        phi = co.shapley_esatto(CITTA, v) if v.formula is None else co.shapley_formula(CITTA, v)
        S = co.minimal_set_da_shapley(CITTA, phi)
        assert is_minimal(CITTA, S)
        citta(ax, S, f"{v.nome}: {len(S)} guardie")
        for n, (x, y) in POS.items():
            ax.text(x, y, virgola(phi[n]), ha="center", va="center", fontsize=8.5, fontweight="bold", color="white" if n in S else "black", zorder=5)
    salva("coal_set")

    # confronto con il punto 1: dai risultati degli esperimenti
    with open(QUI.parents[1] / "progetto" / "results" / "coalizionale_confronto.csv", encoding="utf-8") as file:
        dati = list(csv.DictReader(file))
    grafi = list(dict.fromkeys(d["grafo"] for d in dati))
    f, ax = plt.subplots(figsize=(10.6, 3.1))
    serie = (("Shapley v_archi (formula)", "Shapley, v_archi", BLU), ("Shapley v_copertura (MC, 1000)", "Shapley, v_copertura", "#7F7FD5"),
             ("Fictitious Play", "Fictitious Play", VERDE), ("BRD", "BRD", ARANCIO), ("Random order (reference)", "ordine casuale", GRIGIO))
    for k, (metodo, nome, colore) in enumerate(serie):
        val = [float(next(d["dim_media"] for d in dati if d["grafo"] == x and d["metodo"] == metodo)) for x in grafi]
        b = ax.bar([x + (k - 2) * 0.17 for x in range(4)], val, width=0.16, color=colore, label=nome)
        ax.bar_label(b, [virgola(x, 1) for x in val], fontsize=8)
    ax.set_xticks(range(4), ["Traccia", "Regolare", "Erdős-Rényi", "Barabási-Albert"]), ax.set_ylim(0, 82)
    ax.set_ylabel("guardie (media)"), ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=5, fontsize=9, loc="upper center")
    salva("coal_confronto")


if __name__ == "__main__":
    controlla("Slide_coalizionale.tex", co, reti={"tre": TRE, "cinque": CINQUE})
    controlla_righe("Slide_coalizionale.tex", co)
    tabelle()
    figure()
