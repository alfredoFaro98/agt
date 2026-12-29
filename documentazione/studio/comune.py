"""Pezzi comuni alle slide di studio: controlli su codice ed esempi, cittadina, disegni.

`controlla` ferma la compilazione se una slide non corrisponde al codice:
- le righe nei blocchi \\begin{codice} devono essere davvero nel file spiegato;
- gli esempi nei blocchi \\begin{prova} devono dare il risultato scritto (doctest).
"""
import ast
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


def controlla(slide, modulo, sostituzioni=None, reti=None):
    """`reti`: altri grafi con cui si possono scrivere gli esempi, oltre a `citta`."""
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
        spazio = {**vars(modulo), "citta": CITTA.copy(), "nx": nx, **(reti or {})}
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


def controlla_righe(slide, modulo):
    """Le slide mostrano tutto il codice del file, una volta sola e in ordine, e le
    spiegazioni (\\riga) parlano solo di righe mostrate nella stessa slide."""
    sorgente = Path(modulo.__file__).read_text(encoding="utf-8")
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


def elenco(nomi):
    """A | A e B | A, B e C"""
    nomi = list(nomi)
    return nomi[0] if len(nomi) == 1 else ", ".join(nomi[:-1]) + " e " + nomi[-1]


def tt(x):
    return r"\f{" + str(x) + "}"
