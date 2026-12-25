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
from src.strategico import (  # noqa: E402
    best_response_dynamics, fictitious_play, regret_matching,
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

# --- punto 1: gioco strategico --------------------------------------------------
st.header("Punto 1: gioco strategico")
st.caption("Payoff: entrare costa c; restare fuori costa α per ogni vicino rimasto fuori "
           "(0 < c < α). I Pure Nash Equilibria sono esattamente i minimal security set.")
ALGORITMI = {
    "Best Response Dynamics": best_response_dynamics,
    "Fictitious Play (con inerzia)": fictitious_play,
    "Regret Matching": regret_matching,
}
c1, c2, c3 = st.columns(3)
nome_alg = c1.selectbox("Algoritmo", list(ALGORITMI))
seed_alg = c2.number_input("Seed dell'algoritmo", value=0, step=1)
partenza = c3.radio("Partenza", ["Tutti fuori", "Tutti dentro", "Insieme scelto sopra"])
s0 = {"Tutti fuori": None, "Tutti dentro": set(G.nodes), "Insieme scelto sopra": S}[partenza]

risultato = ALGORITMI[nome_alg](G, s0=s0, seed=int(seed_alg))
if risultato.convergito:
    st.success(f"Convergito in {risultato.iterazioni} iterazioni a un minimal security set "
               f"di {len(risultato.insieme)} nodi: {sorted(risultato.insieme)}")
else:
    st.error(f"Nessuna convergenza in {risultato.iterazioni} iterazioni")

# scorrere le iterazioni, come nella figura della traccia
k = st.slider("Iterazione", 0, risultato.iterazioni, risultato.iterazioni) if risultato.iterazioni else 0
S_k = risultato.storia[k]
fig, ax = plt.subplots(figsize=(6, 6))
disegna(G, S_k, ax=ax, titolo=f"Iteration {k}: |S| = {len(S_k)}, "
                              f"archi scoperti = {len(archi_scoperti(G, S_k))}")
st.pyplot(fig)
st.caption("Punti 2-3 (Shapley value e matching con i vendor): in arrivo con le fasi 3-4 del Gantt.")
