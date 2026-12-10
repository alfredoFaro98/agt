"""Esempi della guida a NetworkX (documentazione/guida-networkx.tex).

Esegue, nell'ordine della guida, ogni frammento di codice mostrato nel PDF,
stampa gli output riportati nella guida e genera le figure in
documentazione/figure-networkx/. Gli assert controllano che gli output
scritti nella guida siano quelli veri.

    py documentazione/esempi/networkx-guida.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

FIGURE = Path(__file__).resolve().parent.parent / "figure-networkx"
FIGURE.mkdir(exist_ok=True)


def titolo(testo):
    print(f"\n=== {testo} ===")


# ---------------------------------------------------------------------
titolo("3. Costruire un grafo")
G = nx.Graph()
G.add_node("A")
G.add_nodes_from(["B", "C"])
G.add_edge("A", "B")
G.add_edges_from([("B", "C"), ("C", "D")])   # D non esisteva: viene creato

print(G.number_of_nodes(), G.number_of_edges())
print(list(G.nodes))
print(list(G.edges))
assert (G.number_of_nodes(), G.number_of_edges()) == (4, 3)
assert list(G.nodes) == ["A", "B", "C", "D"]
assert list(G.edges) == [("A", "B"), ("B", "C"), ("C", "D")]

G.add_edge("B", "A")                          # c'è già: non cambia nulla
print(G.number_of_edges())
assert G.number_of_edges() == 3

# ---------------------------------------------------------------------
titolo("4. Come è fatto dentro")
print(G.adj)
print(G["B"])
print(dict(G.adj))
assert dict(G["B"]) == {"A": {}, "C": {}}

# ---------------------------------------------------------------------
titolo("5. Attributi")
G.graph["nome"] = "esempio"
G.nodes["A"]["budget"] = 42
G.add_node("E", budget=7)
G.edges["A", "B"]["peso"] = 2.5
G.add_edge("D", "E", peso=1.0)

print(G.nodes["A"])
print(G.nodes(data=True))
print(G.edges["B", "A"])
print(G["A"])
print(G.nodes(data="budget"))
assert G.nodes["A"] == {"budget": 42}
assert G.edges["B", "A"] == {"peso": 2.5}
assert dict(G.nodes(data="budget")) == {"A": 42, "B": None, "C": None, "D": None, "E": 7}

# ---------------------------------------------------------------------
titolo("6. Interrogare il grafo")
print(list(G.neighbors("C")))
print(G.degree("C"), dict(G.degree))
print(G.has_edge("A", "B"), G.has_edge("A", "C"), "A" in G)
for u, v in G.edges:
    print(u, "-", v)
for u, v, peso in G.edges(data="peso"):
    print(u, v, peso)
assert list(G.neighbors("C")) == ["B", "D"]
assert dict(G.degree) == {"A": 1, "B": 2, "C": 2, "D": 2, "E": 1}

# Modificare il grafo mentre lo si scorre: errore (su una copia, per non rovinare G)
X = G.copy()
try:
    for n in X.nodes:
        if X.degree(n) == 1:
            X.remove_node(n)
except RuntimeError as e:
    print("RuntimeError:", e)
else:
    raise AssertionError("doveva sollevare RuntimeError")
print(list(X.nodes))                 # e intanto "A" è già stato tolto
assert list(X.nodes) == ["B", "C", "D", "E"]

# La soluzione: prima decidere, poi modificare
H = G.copy()
foglie = [n for n in H.nodes if H.degree(n) == 1]
H.remove_nodes_from(foglie)
print(foglie, list(H.nodes))
assert foglie == ["A", "E"] and list(H.nodes) == ["B", "C", "D"]

# ---------------------------------------------------------------------
titolo("7. Il grafo della traccia")
ARCHI_TRACCIA = [
    (0, 12), (0, 19), (0, 8), (1, 2), (1, 3), (1, 18), (2, 7), (2, 14),
    (3, 5), (3, 9), (4, 5), (4, 11), (4, 12), (5, 7), (6, 11), (6, 9),
    (6, 8), (7, 14), (8, 10), (9, 16), (10, 13), (10, 15), (11, 14),
    (12, 19), (13, 18), (13, 15), (15, 16), (16, 17), (17, 18), (17, 19),
]
# Posizioni lette dalla figura della traccia (y verso l'alto)
POS_TRACCIA = {
    7: (0.52, -0.96), 14: (0.98, -1.13), 5: (1.50, -0.96), 4: (2.58, -0.70),
    11: (2.10, -1.19), 12: (3.65, -1.13), 2: (0.48, -1.80), 3: (1.48, -2.09),
    6: (2.83, -2.07), 19: (3.73, -2.05), 0: (4.26, -1.79), 1: (1.10, -2.80),
    9: (2.28, -2.72), 8: (3.86, -2.72), 17: (3.03, -3.08), 18: (2.06, -3.63),
    16: (2.86, -3.70), 10: (3.75, -3.93), 13: (2.88, -4.38), 15: (3.40, -4.51),
}
T = nx.Graph()
T.add_edges_from(ARCHI_TRACCIA)
print(T.number_of_nodes(), T.number_of_edges(), set(dict(T.degree).values()))
assert T.number_of_nodes() == 20 and T.number_of_edges() == 30
assert set(dict(T.degree).values()) == {3}          # 3-regolare


def is_security_set(G, S):
    """Ogni arco ha almeno un estremo in S."""
    return all(u in S or v in S for u, v in G.edges)


def is_minimal(G, S):
    """È un security set e togliendo un nodo qualsiasi smette di esserlo."""
    return is_security_set(G, S) and all(
        not is_security_set(G, S - {i}) for i in S)


S_TRACCIA = {0, 2, 3, 4, 6, 7, 10, 11, 13, 16, 18, 19}   # nodi rossi in figura
print(is_security_set(T, S_TRACCIA), is_minimal(T, S_TRACCIA))
print(is_security_set(T, S_TRACCIA - {7}))
print(is_minimal(T, S_TRACCIA | {12}))
assert is_minimal(T, S_TRACCIA)
assert not is_security_set(T, S_TRACCIA - {7})
assert is_security_set(T, S_TRACCIA | {12}) and not is_minimal(T, S_TRACCIA | {12})


def disegna(G, S, pos, file, titolo_fig=None):
    colori = ["red" if n in S else "white" for n in G.nodes]
    plt.figure(figsize=(4.2, 4.2))
    nx.draw(G, pos, node_color=colori, edgecolors="black", with_labels=True,
            node_size=330, font_size=9)
    if titolo_fig:
        plt.title(titolo_fig, fontsize=10)
    plt.savefig(FIGURE / file, bbox_inches="tight")
    plt.close()


disegna(T, set(), POS_TRACCIA, "traccia-vuoto.pdf")
disegna(T, S_TRACCIA, POS_TRACCIA, "traccia-rossi.pdf")
disegna(T, S_TRACCIA, nx.spring_layout(T, seed=1), "traccia-spring.pdf")

# ---------------------------------------------------------------------
titolo("8. Generatori")
R = nx.random_regular_graph(3, 20, seed=42)
ER = nx.erdos_renyi_graph(20, 0.15, seed=42)
BA = nx.barabasi_albert_graph(20, 2, seed=42)
for nome, X in [("regolare", R), ("Erdős-Rényi", ER), ("Barabási-Albert", BA)]:
    gradi = [d for _, d in X.degree]
    print(f"{nome}: {X.number_of_nodes()} nodi, {X.number_of_edges()} archi, "
          f"grado min {min(gradi)} max {max(gradi)}, connesso {nx.is_connected(X)}")
assert R.number_of_edges() == 30
assert list(nx.isolates(ER)) == [4]                # citato nella guida
assert BA.number_of_edges() == (20 - 2) * 2

# Stesso seed -> stesso grafo
assert nx.utils.graphs_equal(nx.erdos_renyi_graph(20, 0.15, seed=42), ER)

fig, assi = plt.subplots(1, 3, figsize=(10.5, 3.6))
for ax, (nome, X) in zip(assi, [("random_regular_graph(3, 20)", R),
                                ("erdos_renyi_graph(20, 0.15)", ER),
                                ("barabasi_albert_graph(20, 2)", BA)]):
    nx.draw(X, nx.spring_layout(X, seed=1, k=0.6), ax=ax, node_color="white",
            edgecolors="black", with_labels=True, node_size=230, font_size=7)
    ax.set_title(nome, fontsize=9, family="monospace")
plt.savefig(FIGURE / "generatori.pdf", bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------
titolo("9. Leggere un grafo da file (formato SNAP)")
file_snap = FIGURE / "esempio-snap.txt"
file_snap.write_text(
    "# Directed graph: esempio.txt\n"
    "# FromNodeId\tToNodeId\n"
    "1\t2\n2\t1\n2\t3\n3\t3\n",
    encoding="utf-8")
S1 = nx.read_edgelist(file_snap)
print(list(S1.nodes), type(list(S1.nodes)[0]).__name__)
S2 = nx.read_edgelist(file_snap, nodetype=int)
print(list(S2.nodes), list(S2.edges), nx.number_of_selfloops(S2))
S2.remove_edges_from(nx.selfloop_edges(S2))
print(list(S2.edges))
assert list(S1.nodes) == ["1", "2", "3"]
assert list(S2.edges) == [(1, 2), (2, 3)]
file_snap.unlink()

print("\nTutti gli esempi della guida sono corretti.")
