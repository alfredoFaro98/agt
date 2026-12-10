"""Rigenera i risultati e le figure del progetto (seed fissati).

    python esperimenti.py

Per ora controlla il grafo della traccia e ne salva la figura; a ogni fase
del Gantt si aggiunge qui l'esperimento corrispondente (confronto degli
algoritmi, Shapley, matching, classi di grafi), con i risultati in results/
e le figure in figure/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.grafi import S_TRACCIA, disegna, grafo_traccia, is_minimal

CARTELLA = Path(__file__).resolve().parent
FIGURE = CARTELLA / "figure"
RISULTATI = CARTELLA / "results"


def grafo_della_traccia():
    G = grafo_traccia()
    print(f"Grafo della traccia: {G.number_of_nodes()} nodi, {G.number_of_edges()} archi")
    print(f"Insieme rosso della figura minimale: {is_minimal(G, S_TRACCIA)}")
    disegna(G, S_TRACCIA, titolo="Minimal network security set della traccia")
    plt.savefig(FIGURE / "traccia.png", dpi=150, bbox_inches="tight")
    plt.close()


def main():
    FIGURE.mkdir(exist_ok=True)
    RISULTATI.mkdir(exist_ok=True)
    grafo_della_traccia()


if __name__ == "__main__":
    main()
