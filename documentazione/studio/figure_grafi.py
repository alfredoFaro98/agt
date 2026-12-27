"""Figure e controlli delle slide di studio su grafi.py (Slide_grafi.tex).

    ../../progetto/.venv/Scripts/python figure_grafi.py      (lo lancia compila.sh)

Le figure usano le vere funzioni di progetto/src/grafi.py. Prima si controlla che:
- il codice nei blocchi \\begin{codice} sia davvero in grafi.py, riga per riga;
- gli esempi nei blocchi \\begin{prova} diano proprio il risultato scritto (doctest).
"""
import doctest
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[1] / "progetto"))
from src import grafi as g  # noqa: E402

ROSSO, VERDE, ARANCIO, BLU, GRIGIO = "#D62728", "#2E8B57", "#E08A00", "#3333B3", "#8A8A8A"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12})

# La cittadina dei video: sei posti e sette strade
POS = {"Mulino": (0, 2), "Piazza": (1.6, 1.1), "Ponte": (3.2, 2), "Forno": (0, 0), "Scuola": (1.8, -0.4), "Porto": (3.4, 0.3)}
CITTA = nx.Graph([("Mulino", "Piazza"), ("Piazza", "Ponte"), ("Piazza", "Forno"), ("Piazza", "Scuola"),
                  ("Mulino", "Forno"), ("Ponte", "Porto"), ("Scuola", "Porto")])


def controlla():
    tex = (QUI / "Slide_grafi.tex").read_text(encoding="utf-8")
    righe = {r.strip() for r in Path(g.__file__).read_text(encoding="utf-8").splitlines()}
    for blocco in re.findall(r"\\begin\{codice\}\n(.*?)\\end\{codice\}", tex, re.S):
        for r in blocco.splitlines():
            assert not r.strip() or r.strip() in righe, f"non è in grafi.py: {r}"
    rete = Path(tempfile.mkdtemp()) / "rete.txt"
    rete.write_text("# da  a\n1 2\n2 1\n2 3\n3 3\n3 4\n", encoding="utf-8")
    prove = re.findall(r"\\begin\{prova\}\n(.*?)\\end\{prova\}", tex, re.S)
    esegui = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE)
    for k, p in enumerate(prove):
        p = p.replace('"rete.txt"', repr(str(rete)))
        spazio = {**vars(g), "citta": CITTA.copy(), "nx": nx}
        esegui.run(doctest.DocTestParser().get_doctest(p, spazio, f"prova {k + 1}", None, 0))
    assert esegui.failures == 0 and prove
    print(f"codice uguale a grafi.py, {esegui.tries} esempi eseguiti")


def salva(nome):
    plt.savefig(QUI / "figure" / f"{nome}.pdf", bbox_inches="tight")
    plt.close("all")


def citta(ax, S=(), titolo=None, col="black", evidenzia=(), neutra=False):
    """La cittadina: rosso = guardia, strade verdi = controllate, arancioni tratteggiate = scoperte."""
    S = set(S)
    scoperti = {frozenset(e) for e in g.archi_scoperti(CITTA, S)}
    for u, v in CITTA.edges:
        buio = frozenset((u, v)) in scoperti
        buio = buio and not neutra
        ax.plot(*zip(POS[u], POS[v]), color=GRIGIO if neutra else ARANCIO if buio else VERDE, lw=3.5 if buio else 2.5, ls=(0, (2, 1.2)) if buio else "-", zorder=1)
    for n, (x, y) in POS.items():
        if n in evidenzia:
            ax.scatter(x, y, s=1050, facecolors="none", edgecolors=ARANCIO, linewidths=3.5, zorder=2)
        ax.scatter(x, y, s=480, c=ROSSO if n in S else "white", edgecolors="black", linewidths=1.3, zorder=3)
        ax.text(x, y - 0.42, n, ha="center", va="top", fontsize=11, bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85), zorder=4)
    ax.set_xlim(-0.6, 4.0), ax.set_ylim(-1.15, 2.45), ax.set_aspect("equal"), ax.axis("off")
    if titolo:
        ax.set_title(titolo, color=col, fontweight="bold")


def rete(ax, G, pos, titolo=None, size=170, **k):
    nx.draw(G, pos, ax=ax, node_size=size, edgecolors="black", linewidths=0.9, **{"node_color": "white", "edge_color": GRIGIO, "width": 1.3, **k})
    if titolo:
        ax.set_title(titolo)


def figure():
    T, P = g.grafo_traccia(), g.POS_TRACCIA

    # Nodo: numeri oppure parole
    f, a = plt.subplots(1, 2, figsize=(6.4, 2.9))
    H = nx.Graph([(0, 1), (1, 2), (2, 0), (2, 3)])
    rete(a[0], H, {0: (0, 1), 1: (0, 0), 2: (1, 0.5), 3: (2, 0.5)}, "nodi = numeri", 620, with_labels=True)
    a[0].margins(0.2)
    citta(a[1], neutra=True)
    a[1].set_title("nodi = parole")
    salva("nodo")

    # ARCHI_TRACCIA: le prime tre coppie
    f, ax = plt.subplots(figsize=(4.4, 4.1))
    primi = g.ARCHI_TRACCIA[:3]
    rete(ax, T, P, size=260, with_labels=True, font_size=8, edge_color="#D0D0D0")
    nx.draw_networkx_edges(T, P, edgelist=primi, ax=ax, edge_color=BLU, width=3.5)
    salva("archi_traccia")

    # POS_TRACCIA: stessi archi, posizioni diverse
    f, a = plt.subplots(1, 2, figsize=(7.2, 3.5))
    rete(a[0], T, nx.random_layout(T, seed=4), "posizioni a caso", with_labels=True, font_size=7)
    rete(a[1], T, P, "POS_TRACCIA", with_labels=True, font_size=7)
    salva("pos_traccia")

    # S_TRACCIA, con la vera disegna
    f, ax = plt.subplots(figsize=(4.4, 4.1))
    g.disegna(T, g.S_TRACCIA, ax=ax)
    salva("s_traccia")

    # grafo_traccia: gli archi si aggiungono dall'elenco
    f, a = plt.subplots(1, 3, figsize=(9.4, 3.1))
    for ax, k in zip(a, (5, 15, 30)):
        H = nx.Graph(g.ARCHI_TRACCIA[:k])
        H.add_nodes_from(T)
        rete(ax, H, P, f"dopo {k} archi", 90, edge_color=BLU)
    salva("grafo_traccia")

    # grafo_regolare
    f, a = plt.subplots(1, 3, figsize=(9.4, 3.1))
    for ax, d in zip(a, (2, 3, 4)):
        G = g.grafo_regolare(d, 10, seed=1)
        assert {k for _, k in G.degree} == {d}
        rete(ax, G, nx.circular_layout(G), f"d = {d}: ognuno ha {d} vicini", 150, node_color="#BFD3F2")
    salva("regolare")

    # grafo_erdos_renyi: stessi nodi, p crescente
    f, a = plt.subplots(1, 3, figsize=(9.4, 3.1))
    for ax, p in zip(a, (0.1, 0.3, 0.7)):
        G = g.grafo_erdos_renyi(12, p, seed=3)
        rete(ax, G, nx.circular_layout(G), f"p = {p}: {G.number_of_edges()} archi su 66".replace("0.", "0,"), 150, node_color="#BFD3F2")
    salva("erdos_renyi")

    # grafo_barabasi_albert: i nodi arrivano in ordine, quindi i primi k danno la rete al passo k
    B = g.grafo_barabasi_albert(40, 2, seed=3)
    pos = nx.spring_layout(B, seed=2, k=0.35)
    (x0, y0), (x1, y1) = (tuple(fn(p[i] for p in pos.values()) for i in (0, 1)) for fn in (min, max))
    f, a = plt.subplots(1, 3, figsize=(9.4, 3.3))
    for ax, k in zip(a, (5, 15, 40)):
        H = B.subgraph(range(k))
        rete(ax, H, {n: pos[n] for n in H}, f"{k} nodi", [25 + 24 * H.degree(n) for n in H],
             node_color=[ROSSO if H.degree(n) >= 9 else "#BFD3F2" for n in H], width=0.9)
        ax.set_xlim(x0 - 0.1, x1 + 0.1), ax.set_ylim(y0 - 0.1, y1 + 0.1)
    salva("barabasi_albert")

    # seed: stesso seme, stessa rete
    f, a = plt.subplots(1, 3, figsize=(9.4, 2.9))
    reti = [g.grafo_erdos_renyi(10, 0.3, seed=s) for s in (1, 1, 2)]
    assert nx.utils.graphs_equal(*reti[:2]) and set(reti[0].edges) != set(reti[2].edges)
    for ax, G, t in zip(a, reti, ("seed = 1", "ancora seed = 1", "seed = 2")):
        rete(ax, G, nx.circular_layout(G), t, 150, node_color="#BFD3F2", edge_color=BLU if t != "seed = 2" else ARANCIO)
    salva("seed")

    # confronto: quanti vicini hanno i nodi (le reti degli esperimenti)
    f, a = plt.subplots(1, 3, figsize=(9.4, 2.9), sharey=True)
    prove = [("Regolare", g.grafo_regolare(3, 100, seed=1)), ("Erdős-Rényi", g.grafo_erdos_renyi(100, 0.04, seed=2)),
             ("Barabási-Albert", g.grafo_barabasi_albert(100, 2, seed=3))]
    for ax, (t, G) in zip(a, prove):
        c = Counter(d for _, d in G.degree)
        ax.bar(list(c), list(c.values()), color=BLU, width=0.8)
        ax.set_title(f"{t}: massimo {max(c)}"), ax.set_xlabel("numero di vicini"), ax.set_xlim(-1, 22.5)
        ax.spines[["top", "right"]].set_visible(False)
    a[0].set_ylabel("quanti nodi")
    salva("gradi")

    # leggi_edgelist
    f, ax = plt.subplots(figsize=(4.4, 1.5))
    rete(ax, nx.path_graph([1, 2, 3, 4]), {k: (k, 0) for k in range(1, 5)}, size=620, with_labels=True)
    ax.margins(0.15, 0.6)
    salva("edgelist")

    # controlli sulla cittadina
    f, ax = plt.subplots(figsize=(4.6, 3.7))
    citta(ax, {"Piazza"})
    salva("scoperti")

    f, a = plt.subplots(1, 2, figsize=(8.2, 3.3))
    for ax, S in zip(a, ({"Piazza", "Porto"}, {"Piazza", "Porto", "Forno"})):
        ok = g.is_security_set(CITTA, S)
        citta(ax, S, str(ok), VERDE if ok else ROSSO)
    salva("security_set")

    f, ax = plt.subplots(figsize=(4.6, 3.7))
    S = {"Piazza", "Porto", "Forno", "Scuola"}
    assert g.nodi_superflui(CITTA, S) == ["Scuola"]
    citta(ax, S, evidenzia=g.nodi_superflui(CITTA, S))
    salva("superflui")

    f, a = plt.subplots(1, 3, figsize=(11.4, 3.3))
    for ax, S in zip(a, ({"Piazza", "Porto"}, S, {"Piazza", "Porto", "Forno"})):
        ok = g.is_minimal(CITTA, S)
        citta(ax, S, str(ok), VERDE if ok else ROSSO, g.nodi_superflui(CITTA, S))
    salva("minimal")

    # disegna: la stessa rete con tre insiemi diversi
    f, a = plt.subplots(1, 3, figsize=(10.5, 3.5))
    for ax, (S, t) in zip(a, ((set(), "S vuoto"), ({5, 8, 13}, "S = {5, 8, 13}"), (g.S_TRACCIA, "S = S_TRACCIA"))):
        g.disegna(T, S, ax=ax, titolo=t)
    salva("disegna")


if __name__ == "__main__":
    controlla()
    figure()
