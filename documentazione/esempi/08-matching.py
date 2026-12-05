"""Esempi del Lab 8. Esecuzione: python documentazione/esempi/08-matching.py"""
from collections import deque
import networkx as nx


def gale_shapley(proponenti, riceventi):
    # Versione per due insiemi uguali, liste complete e strette.
    n = len(proponenti)
    if len(riceventi) != n:
        raise ValueError("Servono due insiemi della stessa dimensione")
    for liste, altri in ((proponenti, riceventi), (riceventi, proponenti)):
        if any(len(p) != n or set(p) != set(altri) for p in liste.values()):
            raise ValueError("Ogni lista deve contenere tutti gli altri una volta")
    rango = {b: {a: k for k, a in enumerate(p)}
             for b, p in riceventi.items()}
    liberi = deque(proponenti)
    prossimo = dict.fromkeys(proponenti, 0)
    partner = {}  # ricevente -> proponente
    while liberi:
        a = liberi.popleft()
        b = proponenti[a][prossimo[a]]
        prossimo[a] += 1
        if b not in partner:
            partner[b] = a
        elif rango[b][a] < rango[b][partner[b]]:
            liberi.append(partner[b])
            partner[b] = a
        else:
            liberi.append(a)
    return {a: b for b, a in partner.items()}


def coppie_bloccanti(P, R, matching):
    inverso = {b: a for a, b in matching.items()}
    return [(a, b) for a in P for b in R
            if P[a].index(b) < P[a].index(matching[a])
            and R[b].index(a) < R[b].index(inverso[b])]


def matching_costo_minimo(sinistra, destra, costi):
    # sinistra/destra: dizionari nodo -> capacita'.
    # I nodi dei due lati sono distinti; ogni coppia ha capacita' 1.
    G = nx.DiGraph()
    s, t = ("source",), ("sink",)
    for a, c in sinistra.items():
        G.add_edge(s, a, capacity=c, weight=0)
    for b, c in destra.items():
        G.add_edge(b, t, capacity=c, weight=0)
    for (a, b), costo in costi.items():
        G.add_edge(a, b, capacity=1, weight=costo)
    # Prima cardinalita' massima, poi costo minimo a quella cardinalita'.
    F = nx.maximum_flow_value(G, s, t)
    nx.set_node_attributes(G, 0, "demand")
    G.nodes[s]["demand"], G.nodes[t]["demand"] = -F, F
    flusso = nx.min_cost_flow(G)
    coppie = [(a, b) for a, b in costi if flusso[a][b] > 0]
    return coppie, F, nx.cost_of_flow(G, flusso)


if __name__ == "__main__":
    P = dict(A=list("WXYZ"), B=list("YZWX"),
             C=list("WXYZ"), D=list("XZWY"))
    R = dict(W=list("BDAC"), X=list("BCDA"),
             Y=list("ABCD"), Z=list("DBAC"))
    M = gale_shapley(P, R)
    assert M == dict(A="W", B="Y", C="X", D="Z")
    assert coppie_bloccanti(P, R, M) == []
    print("Notebook:", sorted(M.items()), "coppie bloccanti: 0")
    costi = {("A", "X"): 1, ("A", "Y"): 5,
             ("B", "Y"): 1, ("B", "Z"): 1,
             ("C", "X"): 5, ("C", "Z"): 1}
    coppie, F, costo = matching_costo_minimo(
        dict.fromkeys("ABC", 1), dict.fromkeys("XYZ", 1), costi)
    assert (F, costo) == (3, 3)
    print("Flusso:", sorted(coppie), "valore:", F, "costo:", costo)
    _, F, _ = matching_costo_minimo(
        {"A": 1, "B": 1}, {"X": 2, "Y": 1},
        {("A", "Y"): 1, ("B", "Y"): 1})
    assert F == 1  # min(capacita' totali)=2 non e' raggiungibile.
    print("Esempio con collo di bottiglia: flusso", F)
