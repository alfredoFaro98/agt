"""Rigenera i risultati e le figure del progetto (seed fissati).

    python esperimenti.py

Ogni funzione corrisponde a un esperimento. I risultati vanno in results/,
le figure in figure/. A ogni fase del Gantt si aggiunge qui l'esperimento
corrispondente.
"""
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # nessuna finestra: le figure si salvano solo su file
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from src.coalizionale import (
    FUNZIONI, V_ARCHI, V_COPERTURA, V_PROTETTI, minimal_set_da_shapley,
    shapley_esatto, shapley_formula, shapley_monte_carlo,
)
from src.matching import (
    assegna_capacita_infinita, assegna_capacita_limitata, assegna_greedy,
    genera_istanza, motivi_unmatched, social_welfare, utility,
)
from src.grafi import (
    POS_TRACCIA, S_TRACCIA, archi_scoperti, disegna, grafo_barabasi_albert,
    grafo_erdos_renyi, grafo_regolare, grafo_traccia, is_minimal,
)
from src.strategico import (
    best_response_dynamics, fictitious_play, regret_matching,
)

CARTELLA = Path(__file__).resolve().parent
FIGURE = CARTELLA / "figure"
RISULTATI = CARTELLA / "results"

ALGORITMI = {
    "BRD": best_response_dynamics,
    "Fictitious Play": fictitious_play,
    "Regret Matching": regret_matching,
}
SEMI = range(20)  # 20 esecuzioni per ogni coppia (algoritmo, grafo)


def grafi_di_prova():
    """Un grafo per ogni classe chiesta dalla traccia, con circa 100 nodi.

    I parametri sono scelti per avere un grado medio simile (circa 3-4),
    così il confronto tra le classi dipende dalla struttura e non dalla
    densità.
    """
    return {
        "Assignment (3-regular, 20 nodes)": grafo_traccia(),
        "Regular (d=3, n=100)": grafo_regolare(3, 100, seed=1),
        "Erdős-Rényi (n=100, p=0.04)": grafo_erdos_renyi(100, 0.04, seed=2),
        "Barabási-Albert (n=100, m=2)": grafo_barabasi_albert(100, 2, seed=3),
    }


# ---------------------------------------------------------------------------
# Esperimento 0: il grafo della traccia
# ---------------------------------------------------------------------------

def grafo_della_traccia():
    G = grafo_traccia()
    print(f"Grafo della traccia: {G.number_of_nodes()} nodi, {G.number_of_edges()} archi")
    print(f"Insieme rosso della figura minimale: {is_minimal(G, S_TRACCIA)}")
    disegna(G, S_TRACCIA, titolo="Minimal network security set of the assignment")
    plt.savefig(FIGURE / "traccia.png", dpi=150, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# Esperimento 1: punto 1, la BRD sul grafo della traccia (come la figura del docente)
# ---------------------------------------------------------------------------

def brd_sulla_traccia(seed: int = 0):
    """Una figura con un pannello per iterazione, nello stile della traccia."""
    G = grafo_traccia()
    r = best_response_dynamics(G, seed=seed)
    n = len(r.storia)
    fig, assi = plt.subplots(1, n, figsize=(5 * n, 5))
    for k, (S, ax) in enumerate(zip(r.storia, assi)):
        disegna(G, S, pos=POS_TRACCIA, ax=ax, titolo=f"Iteration {k}  (|S| = {len(S)})")
    # Testi delle figure in inglese: le stesse figure vanno nelle slide inglesi e italiane.
    fig.suptitle(f"Best Response Dynamics on the assignment graph (seed {seed}, start: nobody in)")
    plt.savefig(FIGURE / "brd_traccia.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"BRD sulla traccia: {r.iterazioni} iterazioni, |S| = {len(r.insieme)}, "
          f"minimale: {is_minimal(G, r.insieme)}")


# ---------------------------------------------------------------------------
# Esperimento 2: punto 1, confronto dei tre algoritmi
# ---------------------------------------------------------------------------

def confronto_algoritmi_strategici():
    """Ogni algoritmo, su ogni grafo di prova, con 20 seed diversi.

    Per ogni esecuzione si registrano: convergenza, iterazioni, dimensione
    del security set trovato, tempo. La tabella riassuntiva conta anche
    quanti insiemi diversi trova ogni algoritmo con i 20 seed: un modo per
    vedere quanto esplora lo spazio degli equilibri.
    """
    righe = []
    for nome_grafo, G in grafi_di_prova().items():
        for nome_alg, alg in ALGORITMI.items():
            for seed in SEMI:
                inizio = time.perf_counter()
                r = alg(G, seed=seed)
                righe.append({
                    "grafo": nome_grafo, "algoritmo": nome_alg, "seed": seed,
                    "convergito": r.convergito,
                    "minimale": is_minimal(G, r.insieme),
                    "iterazioni": r.iterazioni,
                    "dimensione": len(r.insieme),
                    "secondi": time.perf_counter() - inizio,
                    "insieme": tuple(sorted(r.insieme)),
                })
    dati = pd.DataFrame(righe)
    dati.drop(columns="insieme").to_csv(RISULTATI / "strategico_esecuzioni.csv", index=False)

    riassunto = (dati.groupby(["grafo", "algoritmo"], sort=False)
                 .agg(convergenze=("convergito", "sum"),
                      minimali=("minimale", "sum"),
                      iter_media=("iterazioni", "mean"),
                      iter_max=("iterazioni", "max"),
                      dim_media=("dimensione", "mean"),
                      dim_min=("dimensione", "min"),
                      dim_max=("dimensione", "max"),
                      insiemi_distinti=("insieme", "nunique"),
                      ms_medi=("secondi", lambda x: 1000 * x.mean()))
                 .reset_index())
    riassunto.to_csv(RISULTATI / "strategico_confronto.csv", index=False)
    _scrivi_markdown(riassunto, RISULTATI / "strategico_confronto.md",
                     f"Confronto dei tre algoritmi del punto 1 ({len(SEMI)} seed per cella)")
    print("\nConfronto degli algoritmi (punto 1):")
    print(riassunto.to_string(index=False, float_format=lambda x: f"{x:.1f}"))
    return dati  # le singole esecuzioni servono anche al confronto con il punto 2


def convergenza_algoritmi(seed: int = 0):
    """Andamento degli archi scoperti e della dimensione di S, iterazione per iterazione.

    Una riga di grafici per ogni grafo di prova: a sinistra gli archi
    scoperti (0 = è un security set), a destra |S|. Si vede come la BRD
    copre subito tutto e poi toglie i superflui, mentre FP e RM oscillano
    prima di stabilizzarsi.
    """
    grafi = grafi_di_prova()
    fig, assi = plt.subplots(len(grafi), 2, figsize=(12, 3.2 * len(grafi)))
    for riga, (nome_grafo, G) in zip(assi, grafi.items()):
        for nome_alg, alg in ALGORITMI.items():
            r = alg(G, seed=seed)
            scoperti = [len(archi_scoperti(G, S)) for S in r.storia]
            dimensioni = [len(S) for S in r.storia]
            riga[0].plot(scoperti, label=nome_alg, marker=".")
            riga[1].plot(dimensioni, label=nome_alg, marker=".")
        riga[0].set_title(f"{nome_grafo}: uncovered edges")
        riga[1].set_title(f"{nome_grafo}: |S|")
        for ax in riga:
            ax.set_xscale("symlog")  # le prime iterazioni sono le più interessanti
            ax.set_xlabel("iteration")
            ax.grid(alpha=0.3)
        riga[0].legend()
    fig.tight_layout()
    plt.savefig(FIGURE / "strategico_convergenza.png", dpi=150, bbox_inches="tight")
    plt.close()


def soluzioni_sulla_traccia(seed: int = 0):
    """Il minimal set trovato da ciascun algoritmo sul grafo della traccia."""
    G = grafo_traccia()
    fig, assi = plt.subplots(1, len(ALGORITMI), figsize=(5 * len(ALGORITMI), 5))
    for ax, (nome_alg, alg) in zip(assi, ALGORITMI.items()):
        r = alg(G, seed=seed)
        disegna(G, r.insieme, pos=POS_TRACCIA, ax=ax,
                titolo=f"{nome_alg}: |S| = {len(r.insieme)}, {r.iterazioni} iterations")
    plt.savefig(FIGURE / "strategico_soluzioni_traccia.png", dpi=150, bbox_inches="tight")
    plt.close()


# ---------------------------------------------------------------------------
# Esperimento 3: punto 2, Shapley value sul grafo della traccia
# ---------------------------------------------------------------------------

def shapley_sulla_traccia():
    """Shapley esatto (2^20 coalizioni) delle tre characteristic function.

    Controlla che le formule chiuse coincidano con il calcolo esatto, salva
    i valori in una tabella e disegna, per ogni funzione, lo Shapley value
    (colore dei nodi) e il minimal set che se ne ricava.
    Osservazione: il grafo della traccia è 3-regolare, e su un grafo
    regolare le due formule chiuse danno lo stesso valore a tutti i nodi
    (d/2 e 1): lì solo v_copertura distingue i nodi.
    """
    G = grafo_traccia()
    righe, phi_di, insiemi = [], {}, {}
    for v in FUNZIONI.values():
        inizio = time.perf_counter()
        phi = shapley_esatto(G, v)
        secondi = time.perf_counter() - inizio
        if v.formula is not None:
            formula = shapley_formula(G, v)
            assert max(abs(phi[i] - formula[i]) for i in G) < 1e-9, v.nome
        phi_di[v.nome] = phi
        insiemi[v.nome] = minimal_set_da_shapley(G, phi)
        valori = list(phi.values())
        righe.append({"funzione": v.nome, "phi_min": min(valori), "phi_max": max(valori),
                      "valori_distinti": len({round(x, 12) for x in valori}),
                      "secondi_esatto": secondi,
                      "dimensione_minimal_set": len(insiemi[v.nome]),
                      "minimale": is_minimal(G, insiemi[v.nome])})
    tabella = pd.DataFrame(righe)
    tabella.to_csv(RISULTATI / "coalizionale_traccia.csv", index=False)
    _scrivi_markdown(tabella, RISULTATI / "coalizionale_traccia.md",
                     "Shapley value esatto sul grafo della traccia (20 nodi, 2^20 coalizioni)")
    print("\nShapley esatto sulla traccia (punto 2):")
    print(tabella.to_string(index=False))

    # valori di v_copertura nodo per nodo: sono quelli che contano su questo grafo
    pd.DataFrame({"nodo": list(G.nodes), **{k: [phi_di[k][i] for i in G.nodes] for k in phi_di}}) \
        .sort_values("v_copertura", ascending=False) \
        .to_csv(RISULTATI / "coalizionale_traccia_valori.csv", index=False)

    fig, assi = plt.subplots(2, 3, figsize=(15, 10))
    for col, nome in enumerate(phi_di):
        phi = phi_di[nome]
        ax = assi[0, col]
        disegni = nx.draw_networkx_nodes(G, POS_TRACCIA, ax=ax, node_color=[phi[i] for i in G.nodes],
                                         cmap="Blues", edgecolors="black", node_size=300)
        nx.draw_networkx_edges(G, POS_TRACCIA, ax=ax)
        nx.draw_networkx_labels(G, POS_TRACCIA, ax=ax, font_size=8)
        fig.colorbar(disegni, ax=ax, shrink=0.7)
        ax.set_title(f"{nome}: exact Shapley value")
        ax.axis("off")
        disegna(G, insiemi[nome], pos=POS_TRACCIA, ax=assi[1, col],
                titolo=f"{nome}: minimal set, |S| = {len(insiemi[nome])}")
    fig.tight_layout()
    plt.savefig(FIGURE / "coalizionale_traccia.png", dpi=150, bbox_inches="tight")
    plt.close()


def monte_carlo_errore():
    """Errore della stima Monte Carlo al crescere dei campioni (grafo della traccia).

    Per ogni numero di campioni N e 10 seed: errore assoluto medio rispetto
    allo Shapley esatto. Per v_copertura si misura anche quante volte il
    minimal set ricavato dalla stima coincide con quello ricavato dal valore
    esatto. Per le altre due funzioni non ha senso: sul grafo regolare tutti i
    valori esatti sono uguali e conta solo l'ordine con cui si rompono i pareggi.
    """
    G = grafo_traccia()
    campioni = [10, 30, 100, 300, 1000, 3000, 10000]
    righe = []
    for v in FUNZIONI.values():
        esatto = shapley_esatto(G, v)
        S_esatto = minimal_set_da_shapley(G, esatto)
        for N in campioni:
            for seed in range(10):
                stima = shapley_monte_carlo(G, v, campioni=N, seed=seed)
                righe.append({"funzione": v.nome, "campioni": N, "seed": seed,
                              "errore_medio": sum(abs(stima[i] - esatto[i]) for i in G) / len(G),
                              "stesso_minimal_set": minimal_set_da_shapley(G, stima) == S_esatto})
    dati = pd.DataFrame(righe)
    riassunto = (dati.groupby(["funzione", "campioni"], sort=False)
                 .agg(errore_medio=("errore_medio", "mean"),
                      stesso_minimal_set=("stesso_minimal_set", "mean"))
                 .reset_index())
    riassunto.to_csv(RISULTATI / "coalizionale_monte_carlo.csv", index=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for nome, gruppo in riassunto.groupby("funzione", sort=False):
        ax1.loglog(gruppo["campioni"], gruppo["errore_medio"], marker="o", label=nome)
    rif = riassunto[riassunto["funzione"] == "v_archi"]
    ax1.loglog(rif["campioni"], rif["errore_medio"].iloc[0] * (rif["campioni"].iloc[0] / rif["campioni"]) ** 0.5,
               "k--", label=r"$\propto 1/\sqrt{N}$")
    ax1.set_xlabel("Monte Carlo samples N")
    ax1.set_ylabel("mean absolute error")
    ax1.set_title("Monte Carlo error vs exact Shapley value")
    ax1.legend()
    ax1.grid(alpha=0.3, which="both")
    # Segnale contro rumore: i valori esatti di v_copertura sono quasi uguali
    # (il grafo è regolare), quindi anche con molti campioni le stime non
    # riescono a ordinarli come il valore esatto.
    esatto = shapley_esatto(G, V_COPERTURA)
    ordine = sorted(G.nodes, key=lambda i: -esatto[i])
    x = range(len(ordine))
    ax2.bar(x, [esatto[i] for i in ordine], color="lightgray", label="exact")
    for N, stile in [(1000, "C1o"), (10000, "C3s")]:
        stima = shapley_monte_carlo(G, V_COPERTURA, campioni=N, seed=0)
        ax2.plot(x, [stima[i] for i in ordine], stile, label=f"Monte Carlo, N = {N}")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(ordine, fontsize=7)
    ax2.set_ylim(0.9 * min(esatto.values()), 1.1 * max(esatto.values()))
    ax2.set_xlabel("node (sorted by exact value)")
    ax2.set_title("v_copertura on the assignment graph: signal vs noise")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    plt.savefig(FIGURE / "coalizionale_monte_carlo.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("\nMonte Carlo (punto 2):")
    print(riassunto.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


# ---------------------------------------------------------------------------
# Esperimento 4: punto 2, confronto tra approccio coalizionale e strategico
# ---------------------------------------------------------------------------

CAMPIONI_MC = 1000  # campioni Monte Carlo per v_copertura sui grafi da 100 nodi


def confronto_coalizionale_strategico(strategico: pd.DataFrame):
    """Minimal set ottenuti dallo Shapley value e dai tre algoritmi del punto 1.

    Metodi coalizionali, su ogni grafo di prova:
      - v_archi e v_protetti con la formula chiusa (deterministici: un solo insieme);
      - v_copertura con Monte Carlo (CAMPIONI_MC campioni, 20 seed);
      - riferimento: la stessa procedura con un ordine casuale dei nodi al posto
        dello Shapley value (20 seed), per vedere quanto aiuta lo Shapley value.
    I risultati del punto 1 (`strategico`, 20 seed) completano la tabella.
    Ogni insieme è controllato: deve essere un minimal set (quindi un PNE).
    """
    import random
    righe = []
    for nome_grafo, G in grafi_di_prova().items():
        def registra(metodo, seed, calcola_phi):
            inizio = time.perf_counter()
            phi = calcola_phi()
            S = minimal_set_da_shapley(G, phi)
            secondi = time.perf_counter() - inizio
            assert is_minimal(G, S), (nome_grafo, metodo, seed)
            righe.append({"grafo": nome_grafo, "metodo": metodo, "seed": seed,
                          "dimensione": len(S), "secondi": secondi,
                          "insieme": tuple(sorted(S))})

        registra("Shapley v_archi (formula)", 0, lambda: shapley_formula(G, V_ARCHI))
        registra("Shapley v_protetti (formula)", 0, lambda: shapley_formula(G, V_PROTETTI))
        for seed in SEMI:
            registra(f"Shapley v_copertura (MC, {CAMPIONI_MC})", seed,
                     lambda: shapley_monte_carlo(G, V_COPERTURA, CAMPIONI_MC, seed=seed))
            rng = random.Random(seed)
            registra("Random order (reference)", seed, lambda: {i: rng.random() for i in G})

    coal = pd.DataFrame(righe)
    strat = strategico.rename(columns={"algoritmo": "metodo"})[
        ["grafo", "metodo", "seed", "dimensione", "secondi", "insieme"]]
    tutti = pd.concat([coal, strat], ignore_index=True)
    riassunto = (tutti.groupby(["grafo", "metodo"], sort=False)
                 .agg(esecuzioni=("dimensione", "size"),
                      dim_media=("dimensione", "mean"),
                      dim_min=("dimensione", "min"),
                      dim_max=("dimensione", "max"),
                      insiemi_distinti=("insieme", "nunique"),
                      ms_medi=("secondi", lambda x: 1000 * x.mean()))
                 .reset_index())
    riassunto.to_csv(RISULTATI / "coalizionale_confronto.csv", index=False)
    _scrivi_markdown(riassunto, RISULTATI / "coalizionale_confronto.md",
                     "Minimal set: approccio coalizionale (Shapley) e strategico (punto 1)")
    print("\nConfronto coalizionale vs strategico (punto 2):")
    print(riassunto.to_string(index=False, float_format=lambda x: f"{x:.1f}"))

    # figura: dimensione media del minimal set per metodo e classe di grafo
    grafi = list(dict.fromkeys(riassunto["grafo"]))
    metodi = list(dict.fromkeys(riassunto["metodo"]))
    fig, assi = plt.subplots(1, len(grafi), figsize=(4.2 * len(grafi), 4.5))
    for ax, nome_grafo in zip(assi, grafi):
        parte = riassunto[riassunto["grafo"] == nome_grafo].set_index("metodo").loc[metodi]
        colori = ["C2" if m.startswith("Shapley") else "C7" if m.startswith("Random") else "C0"
                  for m in metodi]
        ax.barh(range(len(metodi)), parte["dim_media"], color=colori,
                xerr=[parte["dim_media"] - parte["dim_min"], parte["dim_max"] - parte["dim_media"]],
                capsize=3)
        ax.set_yticks(range(len(metodi)))
        ax.set_yticklabels(metodi if ax is assi[0] else [], fontsize=8)
        ax.set_xlim(left=0.8 * parte["dim_min"].min())
        ax.set_title(nome_grafo, fontsize=9)
        ax.set_xlabel("|S| (mean, min-max)")
        ax.invert_yaxis()
    fig.suptitle("Size of the minimal set: coalitional (green), strategic (blue), random order (grey)")
    fig.tight_layout()
    plt.savefig(FIGURE / "coalizionale_confronto.png", dpi=150, bbox_inches="tight")
    plt.close()
    return riassunto


# ---------------------------------------------------------------------------
# Esperimento 5: punto 3, assegnazione ai vendor
# ---------------------------------------------------------------------------

N_VENDOR = 5  # la traccia non fissa il numero di vendor: ne usiamo 5


def _giocatori(G):
    """I giocatori del punto 3: il minimal set trovato dalla BRD (punto 1, seed 0)."""
    return sorted(best_response_dynamics(G, seed=0).insieme)


def matching_sulla_traccia(seed: int = 0):
    """Esempio completo sul grafo della traccia: 5 vendor, caso 1 e caso 2.

    Nel caso 2 ogni vendor ha 2 articoli: 10 articoli per 13 giocatori, quindi
    la capacità è sicuramente un vincolo. Salva le tabelle dei dati e delle
    assegnazioni e una figura con i nodi colorati per vendor.
    """
    G = grafo_traccia()
    ist = genera_istanza(_giocatori(G), N_VENDOR, seed=seed)
    limitata = ist.con_capacita([2] * N_VENDOR)
    casi = {"case 1: unlimited items": (ist, assegna_capacita_infinita(ist)),
            "case 2: 2 items per vendor": (limitata, assegna_capacita_limitata(limitata))}

    pd.DataFrame({"vendor": range(N_VENDOR), "prezzo": ist.prezzo, "livello": ist.livello,
                  "articoli_caso_2": limitata.capacita}) \
        .to_csv(RISULTATI / "matching_traccia_vendor.csv", index=False)
    righe = []
    for i in ist.giocatori:
        riga = {"giocatore": i, "budget": ist.budget[i]}
        for nome, (istanza, a) in casi.items():
            k = a[i]
            chiave = "caso_1" if nome.startswith("case 1") else "caso_2"
            riga[f"vendor_{chiave}"] = "-" if k is None else k
            riga[f"utility_{chiave}"] = 0.0 if k is None else utility(ist.budget[i], ist.prezzo[k], ist.livello[k])
        righe.append(riga)
    tabella = pd.DataFrame(righe)
    tabella.to_csv(RISULTATI / "matching_traccia.csv", index=False)
    _scrivi_markdown(tabella, RISULTATI / "matching_traccia.md",
                     "Assegnazione ai vendor sul grafo della traccia (5 vendor; caso 2: 2 articoli ciascuno)")

    colori_vendor = plt.cm.tab10.colors
    fig, assi = plt.subplots(1, 2, figsize=(13, 5.8))
    for ax, (nome, (istanza, a)) in zip(assi, casi.items()):
        colori = []
        for v in G.nodes:
            if v not in a:
                colori.append("white")                       # non è nel minimal set
            elif a[v] is None:
                colori.append("lightgray")                   # unmatched
            else:
                colori.append(colori_vendor[a[v]])
        nx.draw(G, POS_TRACCIA, ax=ax, node_color=colori, edgecolors="black",
                with_labels=True, node_size=380, font_size=8)
        unmatched = sum(k is None for k in a.values())
        ax.set_title(f"{nome}\nsocial welfare = {social_welfare(istanza, a):.2f}, unmatched = {unmatched}")
    legenda = [plt.Line2D([], [], marker="o", ls="", markeredgecolor="black", markersize=10,
                          markerfacecolor=colori_vendor[k],
                          label=f"vendor {k}: price {ist.prezzo[k]}, level {ist.livello[k]}")
               for k in range(N_VENDOR)]
    legenda.append(plt.Line2D([], [], marker="o", ls="", markeredgecolor="black", markersize=10,
                              markerfacecolor="lightgray", label="unmatched"))
    fig.legend(handles=legenda, loc="lower center", ncol=3, fontsize=9)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    plt.savefig(FIGURE / "matching_traccia.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("\nMatching sulla traccia (punto 3):")
    print(f"vendor (prezzo, livello): {list(zip(ist.prezzo, ist.livello))}")
    print(tabella.to_string(index=False))


def confronto_matching():
    """Caso 1 e caso 2 su ogni classe di grafo, con 20 istanze casuali.

    Caso 2: ogni vendor ha un numero casuale di articoli in [1, ceil(|S|/5)],
    quindi in media circa metà dei giocatori trova posto. Si confrontano il
    welfare ottimo con capacità infinite, l'ottimo con capacità limitate e il
    greedy (ordine casuale); gli unmatched sono divisi per motivo.
    """
    import math
    righe = []
    for nome_grafo, G in grafi_di_prova().items():
        giocatori = _giocatori(G)
        cmax = math.ceil(len(giocatori) / N_VENDOR)
        for seed in SEMI:
            ist = genera_istanza(giocatori, N_VENDOR, seed=seed, capacita_max=cmax)
            infinita = assegna_capacita_infinita(ist)
            ottima = assegna_capacita_limitata(ist)
            greedy = assegna_greedy(ist, seed=seed)
            motivi = motivi_unmatched(ist, ottima)
            righe.append({
                "grafo": nome_grafo, "seed": seed, "giocatori": len(giocatori),
                "articoli_totali": sum(ist.capacita),
                "welfare_infinito": social_welfare(ist, infinita),
                "welfare_limitato_ottimo": social_welfare(ist, ottima),
                "welfare_limitato_greedy": social_welfare(ist, greedy),
                "unmatched_caso_1": sum(k is None for k in infinita.values()),
                "unmatched_budget": list(motivi.values()).count("budget"),
                "unmatched_capacita": list(motivi.values()).count("capacità"),
                # equità: chi resta fuori per capacità ha in genere poco budget
                "budget_medio_abbinati": _media([ist.budget[i] for i, k in ottima.items() if k is not None]),
                "budget_medio_esclusi_capacita": _media([ist.budget[i] for i, m in motivi.items() if m == "capacità"]),
            })
    dati = pd.DataFrame(righe)
    dati.to_csv(RISULTATI / "matching_esecuzioni.csv", index=False)
    riassunto = dati.drop(columns="seed").groupby("grafo", sort=False).mean().reset_index()
    riassunto["greedy_su_ottimo_%"] = 100 * riassunto["welfare_limitato_greedy"] / riassunto["welfare_limitato_ottimo"]
    riassunto.to_csv(RISULTATI / "matching_confronto.csv", index=False)
    _scrivi_markdown(riassunto, RISULTATI / "matching_confronto.md",
                     f"Punto 3: medie su {len(SEMI)} istanze per grafo ({N_VENDOR} vendor)")
    print("\nConfronto matching (punto 3):")
    print(riassunto.to_string(index=False, float_format=lambda x: f"{x:.2f}"))


def welfare_e_capacita():
    """Come cambiano welfare e unmatched quando gli articoli diventano scarsi.

    Tutti i vendor hanno lo stesso numero di articoli c = ceil(r * |S| / 5),
    per r da 0.1 a 1.5 (r = articoli totali / giocatori, circa). Welfare in
    percentuale del caso 1 (articoli infiniti), media su 20 istanze e sulle
    4 classi di grafi: il grafo conta solo per il numero di giocatori.
    """
    import math
    rapporti = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5]
    righe = []
    for nome_grafo, G in grafi_di_prova().items():
        giocatori = _giocatori(G)
        for seed in SEMI:
            ist = genera_istanza(giocatori, N_VENDOR, seed=seed)
            w_inf = social_welfare(ist, assegna_capacita_infinita(ist))
            for r in rapporti:
                lim = ist.con_capacita([math.ceil(r * len(giocatori) / N_VENDOR)] * N_VENDOR)
                ottima = assegna_capacita_limitata(lim)
                motivi = motivi_unmatched(lim, ottima)
                righe.append({"grafo": nome_grafo, "seed": seed, "rapporto": r,
                              "ottimo_%": 100 * social_welfare(lim, ottima) / w_inf,
                              "greedy_%": 100 * social_welfare(lim, assegna_greedy(lim, seed=seed)) / w_inf,
                              "unmatched_budget_%": 100 * list(motivi.values()).count("budget") / len(giocatori),
                              "unmatched_capacita_%": 100 * list(motivi.values()).count("capacità") / len(giocatori)})
    dati = pd.DataFrame(righe)
    riassunto = dati.drop(columns=["grafo", "seed"]).groupby("rapporto").mean().reset_index()
    riassunto.to_csv(RISULTATI / "matching_capacita.csv", index=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    ax1.plot(riassunto["rapporto"], riassunto["ottimo_%"], "o-", label="planner (optimal)")
    ax1.plot(riassunto["rapporto"], riassunto["greedy_%"], "s--", label="greedy, random order")
    ax1.set_xlabel("total items / players")
    ax1.set_ylabel("social welfare (% of unlimited items)")
    ax1.set_title("Social welfare with limited items")
    ax1.legend()
    ax1.grid(alpha=0.3)
    ax2.stackplot(riassunto["rapporto"], riassunto["unmatched_budget_%"], riassunto["unmatched_capacita_%"],
                  labels=["unmatched: budget", "unmatched: capacity"], colors=["C7", "C3"], alpha=0.8)
    ax2.set_xlabel("total items / players")
    ax2.set_ylabel("% of players")
    ax2.set_title("Unmatched players (optimal assignment)")
    ax2.legend()
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    plt.savefig(FIGURE / "matching_capacita.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("\nWelfare e capacità (punto 3):")
    print(riassunto.to_string(index=False, float_format=lambda x: f"{x:.1f}"))


# ---------------------------------------------------------------------------
# Utilità
# ---------------------------------------------------------------------------

def _media(valori):
    """Media di una lista; NaN se è vuota (pandas la ignora nelle medie)."""
    return sum(valori) / len(valori) if valori else float("nan")


def _scrivi_markdown(tabella: pd.DataFrame, percorso: Path, titolo: str):
    """Scrive una tabella in Markdown senza dipendenze esterne (niente tabulate)."""
    def cella(x):
        return f"{x:.1f}" if isinstance(x, float) else str(x)
    righe = [f"# {titolo}", "",
             "| " + " | ".join(tabella.columns) + " |",
             "|" + "---|" * len(tabella.columns)]
    righe += ["| " + " | ".join(cella(x) for x in r) + " |" for r in tabella.itertuples(index=False)]
    percorso.write_text("\n".join(righe) + "\n", encoding="utf-8")


def main():
    # La console di Windows usa cp1252, che non ha la "ő" di Erdős: forziamo UTF-8.
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    FIGURE.mkdir(exist_ok=True)
    RISULTATI.mkdir(exist_ok=True)
    grafo_della_traccia()
    brd_sulla_traccia()
    soluzioni_sulla_traccia()
    convergenza_algoritmi()
    strategico = confronto_algoritmi_strategici()
    shapley_sulla_traccia()
    monte_carlo_errore()
    confronto_coalizionale_strategico(strategico)
    matching_sulla_traccia()
    confronto_matching()
    welfare_e_capacita()


if __name__ == "__main__":
    main()
