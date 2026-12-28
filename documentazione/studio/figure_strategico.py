"""Figure e controlli delle slide di studio su strategico.py (Slide_strategico.tex).

    ../../progetto/.venv/Scripts/python figure_strategico.py      (lo lancia compila.sh)

Le figure usano le vere funzioni di progetto/src/strategico.py; il confronto finale
legge progetto/results/strategico_confronto.csv. Le tabelle "in esecuzione" (figure/passi_*.tex)
rifanno i tre algoritmi annotando le variabili, e controllano di ottenere la stessa storia.
"""
import ast
import csv
import random
import re
from pathlib import Path

import matplotlib.pyplot as plt

from comune import ARANCIO, BLU, CITTA, POS, QUI, ROSSO, VERDE, citta, controlla, salva
from src import strategico as st
from src.grafi import grafo_traccia, is_minimal

SEED_BRD, SEED_FP, SEED_RM = 6, 2, 5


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

    # il vincolo 0 < c < alfa: tre situazioni stabili (nessuno guadagna a cambiare da solo)
    f, a = plt.subplots(1, 3, figsize=(11.4, 3.3))
    for ax, c, S, titolo, buono in ((a[0], 1.5, {"Piazza", "Porto"}, "c = 1,5 (più di α)", False),
                                    (a[1], 0.5, {"Piazza", "Forno", "Porto"}, "c = 0,5", True),
                                    (a[2], 0.0, set(CITTA), "c = 0", False)):
        s = st.profilo_da_insieme(CITTA, S)
        assert all(st.payoff_azione(CITTA, s, i, s[i], c) >= st.payoff_azione(CITTA, s, i, 1 - s[i], c) for i in CITTA)
        assert is_minimal(CITTA, S) == buono
        citta(ax, S, titolo, VERDE if buono else ROSSO)
    salva("strat_vincolo")

    # un profilo: ogni nodo con la sua azione
    S = {"Piazza"}
    s = st.profilo_da_insieme(CITTA, S)
    f, ax = plt.subplots(figsize=(4.6, 3.7))
    citta(ax, S)
    for n, (x, y) in POS.items():
        ax.text(x, y, s[n], ha="center", va="center", fontsize=13, fontweight="bold", color="white" if s[n] else "black", zorder=5)
    salva("strat_profilo")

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
        assert r.convergenza == bool(inerzia)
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
    assert r.convergenza and all(c[-1] <= 0 for c in curve.values())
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


def controlla_righe(slide):
    """Le slide mostrano tutto il codice del file, una volta sola e in ordine, e le
    spiegazioni (\\riga) parlano solo di righe mostrate nella stessa slide."""
    sorgente = Path(st.__file__).read_text(encoding="utf-8")
    docstring = set()
    for n in ast.walk(ast.parse(sorgente)):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and ast.get_docstring(n):
            docstring |= set(range(n.body[0].lineno, n.body[0].end_lineno + 1))
    righe = sorgente.splitlines()
    sopra = set()  # commenti che spiegano la funzione, subito sopra: si leggono nel file
    for k, r in enumerate(righe):
        if r.strip().startswith(("def ", "@")):
            while righe[k - 1].strip().startswith("#"):
                sopra.add(k)
                k -= 1
    attese = [k for k, r in enumerate(righe, 1)
              if r.strip() and k not in docstring | sopra and not r.startswith("#")]
    tex = (QUI / slide).read_text(encoding="utf-8")
    mostrate = []
    for frame in re.findall(r"\\begin\{frame\}.*?\\end\{frame\}", tex, re.S):
        qui = [k for a, b in re.findall(r"\\righe\{(\d+)\}\{(\d+)\}", frame) for k in range(int(a), int(b) + 1)]
        for a, b in re.findall(r"\\riga\{(\d+)(?:-(\d+))?\}", frame):
            assert int(a) in qui and int(b or a) in qui, f"riga {a}-{b} spiegata ma non mostrata"
        mostrate += qui
    assert mostrate == sorted(set(mostrate)), "righe ripetute o fuori ordine"
    mancano = sorted(set(attese) - set(mostrate))
    assert not mancano, f"righe di codice mai mostrate: {mancano}"
    print(f"{slide}: mostrate tutte le {len(attese)} righe di codice")


def num(x):
    return f"{x + 0:.2f}".rstrip("0").rstrip(".").replace("-", "$-$").replace(".", "{,}")


def tabella(nome, colonne, intestazione, righe):
    """Scrive figure/<nome>.tex; una riga None diventa una linea di separazione,
    una stringa (vedi `ferma`) occupa tutta la larghezza."""
    corpo = "\n".join("\\midrule" if r is None
                      else rf"\multicolumn{{{len(intestazione)}}}{{@{{}}l@{{}}}}{{{r}}}\\" if isinstance(r, str)
                      else " & ".join(map(str, r)) + r"\\" for r in righe)
    (QUI / "figure" / f"{nome}.tex").write_text(
        f"\\begin{{tabular}}{{@{{}}{colonne}@{{}}}}\n\\toprule\n{' & '.join(intestazione)}\\\\\n\\midrule\n"
        f"{corpo}\n\\bottomrule\n\\end{{tabular}}\n", encoding="utf-8")


def ferma(si, perche):
    """La riga "Ci si ferma?" alla fine di un giro o di un turno."""
    colore, risposta = ("verdecod", "Sì") if si else ("orange!60!black", "No")
    return rf"\textcolor{{{colore}}}{{\textbf{{Ci si ferma? {risposta}}}: {perche}}}"


def elenco(nomi):
    """A | A e B | A, B e C"""
    nomi = list(nomi)
    return nomi[0] if len(nomi) == 1 else ", ".join(nomi[:-1]) + " e " + nomi[-1]


def ferma_brd(cambiati):
    """La BRD si ferma quando in un giro intero nessuno ha cambiato."""
    if cambiati:
        return ferma(False, f"in questo giro {'ha' if len(cambiati) == 1 else 'hanno'} cambiato {elenco(cambiati)}, serve un altro giro")
    return ferma(True, "in un giro intero nessuno ha cambiato, quindi è un equilibrio")


def tt(x):
    return r"\f{" + str(x) + "}"


def passi():
    """I tre algoritmi rifatti riga per riga, annotando le variabili."""
    # BRD: due giri completi (il terzo è a vuoto)
    film, vera = mosse_brd()
    righe, mosse, s = [], 0, {i: 0 for i in CITTA}
    for k, (giro, i, prima, dopo, nuovo) in enumerate(film):
        if k and film[k - 1][0] != giro:
            righe += [ferma_brd([m[1] for m in film if m[0] == giro - 1 and m[2] != m[3]]), None]
        mosse += prima != dopo
        righe.append((giro, i, prima, st._vicini_a_zero(CITTA, s, i), num(st.payoff_azione(CITTA, s, i, 1)),
                      num(st.payoff_azione(CITTA, s, i, 0)), dopo,
                      r"\textbf{sì}" if prima != dopo else "no", mosse))
        s = nuovo
    assert mosse == vera.extra["mosse"] and st.is_pure_nash(CITTA, s)
    righe += [ferma_brd([m[1] for m in film if m[0] == vera.iterazioni and m[2] != m[3]]), None,
              "3\\enspace nessuno dei sei cambia", ferma_brd([])]
    assert vera.iterazioni == 2
    tabella("passi_brd", "clccccccc", ["giro", tt("i"), tt("s[i]"), "vicini a 0", "se entro", "se resto fuori",
                                       tt("br"), "cambia?", tt("mosse")], righe)

    # Fictitious Play: che cosa vede il Mulino
    vera, io = st.fictitious_play(CITTA, seed=SEED_FP), "Mulino"
    rng, s = random.Random(SEED_FP), {i: 0 for i in CITTA}
    volte, righe, storia = dict(s), [], [frozenset()]
    for turni in range(1, vera.iterazioni + 1):
        perdita = {i: sum(1 - volte[j] / turni for j in CITTA[i]) for i in CITTA}
        dado = {i: rng.random() for i in CITTA}
        risposta = {i: 1 if perdita[i] > st.C else 0 if perdita[i] < st.C else s[i] for i in CITTA}
        nuovo = {i: s[i] if dado[i] < 0.5 else risposta[i] for i in CITTA}
        righe.append((turni, volte["Piazza"], volte["Forno"], num(perdita[io]), risposta[io], num(dado[io]),
                      "ripete" if dado[io] < 0.5 else "aggiorna", f"{s[io]} $\\to$ {nuovo[io]}", sum(nuovo.values())))
        s = nuovo
        volte = {i: volte[i] + s[i] for i in CITTA}
        storia.append(st.insieme_da_profilo(s))
    assert storia == vera.storia and vera.convergenza
    tabella("passi_fp", "ccccccccc", [tt("turni"), "volte Piazza", "volte Forno", tt("perdita"), "risposta", "dado",
                                      "che cosa fa", tt("s[Mulino]"), "guardie in città"], righe)

    # Regret Matching: che cosa vede la Piazza
    vera, io = st.regret_matching(CITTA, seed=SEED_RM), "Piazza"
    rng, s, mu = random.Random(SEED_RM), {i: 0 for i in CITTA}, vera.extra["mu"]
    D, righe, storia = {i: [0.0, 0.0] for i in CITTA}, [], [frozenset()]
    for t in range(1, vera.iterazioni + 1):
        diff = {i: st.payoff_azione(CITTA, s, i, 1 - s[i]) - st.payoff_azione(CITTA, s, i, s[i]) for i in CITTA}
        for i in CITTA:
            D[i][s[i]] += diff[i]
        prob = {i: max(D[i][s[i]], 0) / (mu * t) for i in CITTA}
        dado = {i: rng.random() for i in CITTA}
        nuovo = {i: 1 - s[i] if dado[i] < prob[i] else s[i] for i in CITTA}
        if t <= 7:
            righe.append((t, s[io], num(diff[io]), num(D[io][0]), num(D[io][1]), num(prob[io]), num(dado[io]),
                          f"{s[io]} $\\to$ {nuovo[io]}", sum(nuovo.values())))
        s = nuovo
        storia.append(st.insieme_da_profilo(s))
    assert storia == vera.storia
    tabella("passi_rm", "ccccccccc", [tt("t"), tt("k"), "differenza", tt("rimpianto[0]"), tt("rimpianto[1]"),
                                      "probabilità", "dado", tt("s[Piazza]"), "guardie in città"], righe)


if __name__ == "__main__":
    controlla("Slide_strategico.tex", st)
    controlla_righe("Slide_strategico.tex")
    passi()
    figure()
