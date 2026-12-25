"""Rigenera i risultati e le figure del progetto (seed fissati).

    python esperimenti.py

Ogni funzione corrisponde a un esperimento. I risultati vanno in results/,
le figure in figure/. A ogni fase del Gantt si aggiunge qui l'esperimento
corrispondente (Shapley, matching, reti reali).
"""
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # nessuna finestra: le figure si salvano solo su file
import matplotlib.pyplot as plt
import pandas as pd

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
    return riassunto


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
# Utilità
# ---------------------------------------------------------------------------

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
    confronto_algoritmi_strategici()


if __name__ == "__main__":
    main()
