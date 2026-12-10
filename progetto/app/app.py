"""Interfaccia grafica del progetto (Streamlit). Extra: non richiesta dalla traccia.

    streamlit run app/app.py        (dalla cartella progetto)

L'interfaccia non contiene logica: chiama solo le funzioni di src/.
Per ora genera un grafo e controlla un insieme di nodi; gli algoritmi dei
punti 1-3 si aggiungono qui man mano che vengono implementati.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.grafi import (  # noqa: E402
    S_TRACCIA, archi_scoperti, disegna, grafo_barabasi_albert, grafo_erdos_renyi,
    grafo_regolare, grafo_traccia, is_minimal, is_security_set, nodi_superflui,
)

st.set_page_config(page_title="Minimal Network Security Set", layout="wide")
st.title("Minimal Network Security Set")

# --- scelta del grafo ---------------------------------------------------------
with st.sidebar:
    st.header("Grafo")
    tipo = st.selectbox("Classe", ["Traccia", "Regolare", "Erdős-Rényi", "Barabási-Albert"])
    seed = st.number_input("Seed", value=42, step=1)
    if tipo == "Traccia":
        G = grafo_traccia()
    elif tipo == "Regolare":
        n = st.slider("Nodi", 4, 60, 20, step=2)
        d = st.slider("Grado", 1, 6, 3)
        G = grafo_regolare(d, n, seed=int(seed)) if n * d % 2 == 0 else None
    elif tipo == "Erdős-Rényi":
        n = st.slider("Nodi", 2, 60, 20)
        p = st.slider("Probabilità di arco p", 0.0, 1.0, 0.15)
        G = grafo_erdos_renyi(n, p, seed=int(seed))
    else:
        n = st.slider("Nodi", 3, 60, 20)
        m = st.slider("Archi per nodo nuovo m", 1, 5, 2)
        G = grafo_barabasi_albert(n, m, seed=int(seed))

if G is None:
    st.error("Con un grafo regolare nodi × grado deve essere pari.")
    st.stop()

# --- insieme da controllare ---------------------------------------------------
default = sorted(S_TRACCIA) if tipo == "Traccia" else []
S = set(st.multiselect("Nodi nel security set", sorted(G.nodes), default=default))

colonna_grafo, colonna_verifica = st.columns([3, 2])
with colonna_grafo:
    fig, ax = plt.subplots(figsize=(6, 6))
    disegna(G, S, ax=ax)
    st.pyplot(fig)
with colonna_verifica:
    st.metric("Nodi", G.number_of_nodes())
    st.metric("Archi", G.number_of_edges())
    if is_minimal(G, S):
        st.success("Minimal network security set")
    elif is_security_set(G, S):
        st.warning(f"Security set, ma non minimale. Superflui: {sorted(nodi_superflui(G, S))}")
    else:
        st.error(f"Non è un security set. Archi scoperti: {archi_scoperti(G, S)}")
    st.caption("Algoritmi dei punti 1-3: in arrivo con le fasi 2-4 del Gantt.")
