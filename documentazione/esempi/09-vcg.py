"""Lab 9: offerte XOR, pagamenti positivi = somme versate dal bidder."""
import networkx as nx


def compute_winner(bids):
    # Al massimo un bundle per bidder; bundle assegnati disgiunti.
    # Omettere un bidder equivale ad assegnargli l'insieme vuoto, valore 0.
    giocatori = list(bids)
    best, valore_best = [], 0

    def cerca(k, usati, allocazione, valore):
        nonlocal best, valore_best
        if k == len(giocatori):
            if valore > valore_best:
                best, valore_best = allocazione[:], valore
            return
        i = giocatori[k]
        cerca(k + 1, usati, allocazione, valore)
        for bundle, v in bids[i].items():
            if bundle.isdisjoint(usati):
                allocazione.append((i, bundle, v))
                cerca(k + 1, usati | bundle, allocazione, valore + v)
                allocazione.pop()

    cerca(0, frozenset(), [], 0)
    return best, valore_best


def VCG_auction(bids):
    allocazione, W = compute_winner(bids)
    valori = {i: v for i, _, v in allocazione}
    pagamenti = {}
    for i in bids:
        senza_i = {j: b for j, b in bids.items() if j != i}
        _, W_senza = compute_winner(senza_i)
        pagamenti[i] = W_senza - (W - valori.get(i, 0))
    return allocazione, W, pagamenti


def acquisto_cammino(G, s, t):
    cammino = nx.shortest_path(G, s, t, weight="weight")
    archi = list(zip(cammino, cammino[1:]))
    C = sum(G[u][v]["weight"] for u, v in archi)
    trasferimenti = {}
    for u, v in archi:
        H = G.copy()
        H.remove_edge(u, v)
        # NetworkXNoPath: nessuna alternativa, pivot non finito.
        C_senza = nx.shortest_path_length(H, s, t, weight="weight")
        trasferimenti[u, v] = C_senza - (C - G[u][v]["weight"])
    return cammino, C, trasferimenti


if __name__ == "__main__":
    f = frozenset
    slide = {"A": {f("a"): 2, f("b"): 1, f("ab"): 5},
             "B": {f("a"): 5, f("b"): 0, f("ab"): 0},
             "C": {f("a"): 3, f("b"): 2, f("ab"): 6}}
    _, W, p = VCG_auction(slide)
    assert W == 7 and p == {"A": 0, "B": 4, "C": 1}
    print("Slide: welfare", W, "pagamenti", p)
    v = {"a": {f("A"): 2, f("AB"): 5, f("B"): 2, f("D"): 7},
         "b": {f("C"): 10, f("D"): 8},
         "c": {f("CD"): 15, f("D"): 10},
         "d": {f("BC"): 10, f("B"): 8},
         "e": {f("AB"): 11, f("ABCD"): 20}}
    allocazione, W, p = VCG_auction(v)
    assert W == 31 and p == dict(a=0, b=5, c=7, d=0, e=10)
    print("Notebook:", [(i, sorted(b)) for i, b, _ in allocazione])
    print("Welfare:", W, "pagamenti:", p)
    G = nx.Graph()
    G.add_weighted_edges_from([
        ("s", "1", 1), ("1", "2", 2), ("2", "t", 1),
        ("s", "3", 2), ("3", "4", 1), ("4", "t", 2)])
    cammino, C, trasferimenti = acquisto_cammino(G, "s", "t")
    assert C == 4 and trasferimenti == {
        ("s", "1"): 2, ("1", "2"): 3, ("2", "t"): 2}
    print("Cammino:", cammino, "costo:", C, "trasferimenti:", trasferimenti)
