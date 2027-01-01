"""Grafi del progetto: costruzione, verifica dei network security set, disegno.

Tutto funziona su qualsiasi grafo NetworkX non orientato (nx.Graph), come
chiede la traccia. Un network security set S è un insieme di nodi tale che
ogni arco ha almeno un estremo in S (in teoria dei grafi: un vertex cover).
È minimale se togliendo un qualsiasi nodo smette di esserlo.
"""
from __future__ import annotations

from collections.abc import Hashable, Iterable
from pathlib import Path

import networkx as nx

# Il tipo di un nodo: un numero, una stringa o qualsiasi valore che NetworkX accetta come nome.
Nodo = Hashable

# ---------------------------------------------------------------------------
# Il grafo della traccia
# ---------------------------------------------------------------------------

# Archi letti dalla figura della traccia: 20 nodi, 30 archi, 3-regolare.
# Verificato in documentazione/esempi/networkx-guida.py e in tests/test_grafi.py.
ARCHI_TRACCIA: list[tuple[int, int]] = [
    (0, 12), (0, 19), (0, 8), (1, 2), (1, 3), (1, 18), (2, 7), (2, 14),
    (3, 5), (3, 9), (4, 5), (4, 11), (4, 12), (5, 7), (6, 11), (6, 9),
    (6, 8), (7, 14), (8, 10), (9, 16), (10, 13), (10, 15), (11, 14),
    (12, 19), (13, 18), (13, 15), (15, 16), (16, 17), (17, 18), (17, 19),
]

# Posizioni dei nodi lette dalla figura della traccia (y verso l'alto).
POS_TRACCIA: dict[int, tuple[float, float]] = {
    7: (0.52, -0.96), 14: (0.98, -1.13), 5: (1.50, -0.96), 4: (2.58, -0.70),
    11: (2.10, -1.19), 12: (3.65, -1.13), 2: (0.48, -1.80), 3: (1.48, -2.09),
    6: (2.83, -2.07), 19: (3.73, -2.05), 0: (4.26, -1.79), 1: (1.10, -2.80),
    9: (2.28, -2.72), 8: (3.86, -2.72), 17: (3.03, -3.08), 18: (2.06, -3.63),
    16: (2.86, -3.70), 10: (3.75, -3.93), 13: (2.88, -4.38), 15: (3.40, -4.51),
}

# Il minimal network security set disegnato in rosso nella figura della traccia.
S_TRACCIA: frozenset[int] = frozenset({0, 2, 3, 4, 6, 7, 10, 11, 13, 16, 18, 19})


# Costruisce la rete della figura della traccia (20 nodi, 30 archi) dall'elenco ARCHI_TRACCIA.
# DEFINIZIONE: è un grafo 3-regolare, cioè ogni nodo ha esattamente 3 vicini.
# Non è casuale: è sempre lo stesso, copiato dalla figura.
def grafo_traccia() -> nx.Graph:
    """Il grafo regolare delle figure della traccia."""
    G = nx.Graph(nome="traccia")
    G.add_edges_from(ARCHI_TRACCIA)
    return G


# ---------------------------------------------------------------------------
# Generatori delle classi di grafi chieste dalla traccia
# ---------------------------------------------------------------------------

# Crea una rete casuale in cui tutti i nodi hanno lo stesso numero d di vicini.
# DEFINIZIONE (grafo regolare): un grafo è d-regolare se ogni nodo ha esattamente d vicini.
# Nessun nodo è più importante degli altri per numero di collegamenti.
# Esiste solo se n*d è pari (ogni arco ha due estremi) e d < n.
# Esempio: una città in cui da ogni posto partono 3 strade.
def grafo_regolare(d: int, n: int, seed: int | None = None) -> nx.Graph:
    """Grafo casuale con n nodi, tutti di grado d (n*d deve essere pari)."""
    G = nx.random_regular_graph(d, n, seed=seed)
    G.graph["nome"] = f"regolare(d={d}, n={n}, seed={seed})"
    return G


# Crea una rete casuale in cui ogni arco possibile c'è con probabilità p.
# DEFINIZIONE (grafo di Erdős-Rényi, G(n, p)): si parte da n nodi senza archi; per ogni coppia
# di nodi si lancia una moneta truccata e l'arco si mette con probabilità p, in modo indipendente.
# In media ogni nodo ha p*(n-1) vicini: quasi tutti ne hanno un numero vicino alla media.
# Qualche nodo può restare isolato. Esempio: strade costruite del tutto a caso.
def grafo_erdos_renyi(n: int, p: float, seed: int | None = None) -> nx.Graph:
    """Erdős-Rényi: ogni coppia di nodi è collegata con probabilità p."""
    G = nx.erdos_renyi_graph(n, p, seed=seed)
    G.graph["nome"] = f"erdos_renyi(n={n}, p={p}, seed={seed})"
    return G


# Crea una rete con pochi nodi molto collegati (hub) e tanti nodi con pochi vicini.
# DEFINIZIONE (grafo di Barabási-Albert): la rete cresce un nodo alla volta. Ogni nodo nuovo si
# collega a m nodi già presenti, scelti con probabilità proporzionale al loro numero di vicini
# (preferential attachment: chi ha già tanti collegamenti ne riceve altri).
# Il numero di vicini segue una power law: pochi hub con tantissimi archi, tanti nodi con pochi.
# Esempio: una città con pochi grandi incroci e tante stradine.
def grafo_barabasi_albert(n: int, m: int, seed: int | None = None) -> nx.Graph:
    """Barabási-Albert (power law): ogni nodo nuovo si collega a m nodi esistenti."""
    G = nx.barabasi_albert_graph(n, m, seed=seed)
    G.graph["nome"] = f"barabasi_albert(n={n}, m={m}, seed={seed})"
    return G


# Legge una rete da un file di testo, con un arco per riga.
def leggi_edgelist(percorso: str | Path) -> nx.Graph:
    """Legge una rete in formato SNAP (un arco per riga, commenti con #).

    I nodi diventano interi, la rete diventa non orientata (1->2 e 2->1
    sono lo stesso arco) e i cappi vengono tolti: un cappio obbligherebbe il
    suo nodo a stare in ogni network security set.
    """
    G = nx.read_edgelist(percorso, nodetype=int, create_using=nx.Graph)
    G.remove_edges_from(list(nx.selfloop_edges(G)))
    G.graph["nome"] = Path(percorso).stem
    return G


# ---------------------------------------------------------------------------
# Network security set
# ---------------------------------------------------------------------------

# Elenca gli archi non controllati: quelli con tutti e due gli estremi fuori da S.
def archi_scoperti(G: nx.Graph, S: Iterable[Nodo]) -> list[tuple[Nodo, Nodo]]:
    """Gli archi che non hanno nessun estremo in S."""
    S = set(S)
    return [(u, v) for u, v in G.edges if u not in S and v not in S]


# Dice se S è un network security set, cioè se nessun arco resta scoperto (True/False).
def is_security_set(G: nx.Graph, S: Iterable[Nodo]) -> bool:
    """Ogni arco ha almeno un estremo in S."""
    S = set(S)
    return all(u in S or v in S for u, v in G.edges)


# Elenca i nodi di S che sono di troppo: tutti i loro vicini sono già in S.
def nodi_superflui(G: nx.Graph, S: Iterable[Nodo]) -> list[Nodo]:
    """I nodi di S che si possono togliere restando un security set.

    Se S è un security set, un nodo i di S è superfluo esattamente quando
    tutti i suoi vicini sono in S: nessun arco dipende solo da lui.
    """
    S = set(S)
    return [i for i in S if all(j in S for j in G.neighbors(i))]


# Dice se S è un network security set minimale: copre tutto e nessun nodo è di troppo (True/False).
def is_minimal(G: nx.Graph, S: Iterable[Nodo]) -> bool:
    """S è un security set e nessun suo nodo è superfluo."""
    S = set(S)
    return is_security_set(G, S) and not nodi_superflui(G, S)


# ---------------------------------------------------------------------------
# Disegno
# ---------------------------------------------------------------------------

# Disegna la rete: in rosso i nodi di S, in bianco gli altri. Non sceglie i nodi, li mostra soltanto.
def disegna(G: nx.Graph, S: Iterable[Nodo] = (), pos=None, ax=None, titolo=None):
    """Disegna G con i nodi di S in rosso, come nelle figure della traccia.

    pos: posizioni dei nodi; se manca si usa POS_TRACCIA per il grafo della
    traccia, altrimenti uno spring layout con seed fisso (disegno ripetibile).
    Restituisce l'asse di matplotlib.
    """
    import matplotlib.pyplot as plt

    S = set(S)
    if pos is None:
        if set(G.nodes) == set(POS_TRACCIA) and G.graph.get("nome") == "traccia":
            pos = POS_TRACCIA
        else:
            pos = nx.spring_layout(G, seed=1)
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 5))
    colori = ["red" if n in S else "white" for n in G.nodes]
    nx.draw(G, pos, ax=ax, node_color=colori, edgecolors="black",
            with_labels=True, node_size=300, font_size=8)
    if titolo:
        ax.set_title(titolo)
    return ax


# ---------------------------------------------------------------------------
# Controllo del grafo in input
# ---------------------------------------------------------------------------

# Controlla che la rete sia del tipo previsto dal modello e la restituisce così com'è.
# NON la corregge: se non va bene ferma il programma e dice come convertirla.
def controlla_grafo(G: nx.Graph) -> nx.Graph:
    """Il modello vale per grafi semplici, non orientati e senza cappi."""
    if G.is_directed() or G.is_multigraph():
        raise ValueError("serve un grafo semplice non orientato: convertirlo con nx.Graph(G)")
    if nx.number_of_selfloops(G) > 0:
        raise ValueError("il grafo contiene cappi: toglierli con "
                         "G.remove_edges_from(list(nx.selfloop_edges(G)))")
    return G
