"""Pezzi comuni alle slide di studio: controlli su codice ed esempi, cittadina, disegni.

`controlla` ferma la compilazione se una slide non corrisponde al codice:
- le righe nei blocchi \\begin{codice} devono essere davvero nel file spiegato;
- gli esempi nei blocchi \\begin{prova} devono dare il risultato scritto (doctest).
"""
import doctest
import re
import sys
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


def controlla(slide, modulo, sostituzioni=None):
    tex = (QUI / slide).read_text(encoding="utf-8")
    righe = {r.strip() for r in Path(modulo.__file__).read_text(encoding="utf-8").splitlines()}
    for blocco in re.findall(r"\\begin\{codice\}\n(.*?)\\end\{codice\}", tex, re.S):
        for r in blocco.splitlines():
            assert r.strip() in righe | {"", "..."}, f"non è in {modulo.__name__}: {r}"
    prove = re.findall(r"\\begin\{prova\}\n(.*?)\\end\{prova\}", tex, re.S)
    esegui = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS)
    for k, p in enumerate(prove):
        for prima, dopo in (sostituzioni or {}).items():
            p = p.replace(prima, dopo)
        spazio = {**vars(modulo), "citta": CITTA.copy(), "nx": nx}
        esegui.run(doctest.DocTestParser().get_doctest(p, spazio, f"{slide}, prova {k + 1}", None, 0))
    assert esegui.failures == 0 and prove
    print(f"{slide}: codice uguale a {modulo.__name__}, {esegui.tries} esempi eseguiti")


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
