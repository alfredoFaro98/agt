"""Interfaccia grafica del progetto (Streamlit). Extra: non richiesta dalla traccia.

    streamlit run app/app.py        (dalla cartella progetto)

L'interfaccia non contiene logica: chiama solo le funzioni di src/.
Il grafo si sceglie nella barra laterale; poi una scheda per ogni parte:
guida al progetto, verifica di un insieme, punto 1 (gioco strategico), punto 2 (Shapley value),
punto 3 (assegnazione ai vendor). I giocatori del punto 3 sono i nodi del
minimal set trovato nella scheda del punto 1 oppure in quella del punto 2.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.coalizionale import (  # noqa: E402
    FUNZIONI, minimal_set_da_shapley, shapley_esatto, shapley_formula, shapley_monte_carlo,
)
from src.grafi import (  # noqa: E402
    POS_TRACCIA, S_TRACCIA, archi_scoperti, disegna, grafo_barabasi_albert, grafo_erdos_renyi,
    grafo_regolare, grafo_traccia, is_minimal, is_security_set, nodi_superflui,
)
from src.matching import (  # noqa: E402
    assegna_capacita_limitata, assegna_greedy, genera_istanza, motivi_unmatched,
    social_welfare, utility,
)
from src.strategico import (  # noqa: E402
    best_response_dynamics, fictitious_play, regret_matching,
)

st.set_page_config(page_title="Minimal Network Security Set", layout="wide")
st.title("Minimal Network Security Set")

# --- testi della guida (prima scheda) --------------------------------------------
GUIDA = {
    "Il problema in breve": """
Il grafo è una rete: i **nodi** sono computer, gli **archi** i collegamenti.
Vogliamo scegliere su quali nodi mettere una protezione.

- **Security set**: ogni collegamento ha almeno un estremo protetto. Un arco con
  entrambi gli estremi fuori è **scoperto**.
- **Minimale**: non c'è nessun nodo di troppo. Se ne togli uno qualsiasi, qualche
  arco resta scoperto.

Minimale non vuol dire "il più piccolo possibile": uno stesso grafo può avere
minimal set di dimensioni diverse.

Il progetto trova questi insiemi in due modi (punti 1 e 2), poi assegna a ogni
nodo scelto un fornitore di sicurezza (punto 3).
""",
    "Da dove comincio?": """
1. Lascia il grafo della **Traccia** e apri **Verifica di un insieme**: togli un
   nodo e guarda quali archi restano scoperti.
2. In **Punto 1** sposta **Iterazione** da 0 in avanti: vedi i nodi
   che si organizzano da soli.
3. In **Punto 2** guarda quali nodi contano di più.
4. In **Punto 3** attiva **Articoli limitati** e confronta il welfare.
5. Cambia **Classe** di grafo nella barra a sinistra e ripeti. Con Barabási-Albert ci sono
   pochi nodi molto collegati (hub).

Il **seed** fissa il caso: stesso seed, stesso risultato.
""",
    "Punto 1: i nodi decidono da soli": """
Ogni nodo è un giocatore egoista e sceglie se entrare nel set:

- **entrare** costa c;
- **restare fuori** costa α per ogni vicino rimasto fuori.

Poiché c < α, a un nodo conviene entrare se almeno un vicino è fuori, e uscire se
i vicini sono tutti dentro. Quando nessuno vuole più cambiare idea siamo in un
**equilibrio di Nash**, e gli equilibri sono esattamente i minimal security set.

Tre modi di arrivarci:

- **Best Response Dynamics**: uno alla volta, ognuno fa la scelta migliore;
- **Fictitious Play**: ognuno risponde a ciò che gli altri hanno fatto in media;
- **Regret Matching**: ognuno cambia scelta tanto più spesso quanto più rimpiange
  di non averlo fatto prima.
""",
    "Punto 2: quanto conta ogni nodo": """
Qui i nodi collaborano. Una **characteristic function** dà un voto a ogni gruppo
di nodi: per esempio, quanti archi copre.

Lo **Shapley value** di un nodo è il suo contributo medio al voto, quando i nodi
si uniscono al gruppo in ordine casuale.

Per ottenere il set si aggiungono i nodi dal più importante finché tutti gli archi
sono coperti, poi si tolgono quelli di troppo.

Come si calcola:

- **Formula chiusa**: esatta e immediata, ma non esiste per v_copertura;
- **Esatto**: prova tutti i gruppi possibili, solo per grafi piccoli;
- **Monte Carlo**: una stima su ordini casuali; più campioni, più precisione.
""",
    "Punto 3: chi compra da chi": """
Ogni nodo del set ha un **budget** e deve comprare da un **vendor**, che ha un
prezzo e un livello di sicurezza. Se il prezzo supera il budget, l'acquisto è
impossibile.

La **utility** premia un livello alto e un prezzo basso rispetto al budget; **λ**
decide quanto pesa la sicurezza rispetto al risparmio. Si cerca l'assegnazione con
la somma delle utility più alta, il **social welfare**.

- **Articoli infiniti**: ognuno prende il vendor migliore che può permettersi.
- **Articoli limitati**: i nodi si contendono i vendor migliori, e qualcuno può
  restare senza.

Il **greedy** è il termine di paragone: i nodi scelgono uno alla volta, in ordine
casuale, senza coordinarsi.
""",
    "Come leggere i colori": """
- **Verifica e punto 1**: rosso = nel set, bianco = fuori.
- **Punto 2**: blu più scuro = Shapley value più alto; bordo rosso = nel set.
- **Punto 3**: un colore per ogni vendor; bianco con bordo nero = nel set ma senza
  vendor; bordo grigio = non è nel set.
""",
}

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
        G = grafo_regolare(d, n, seed=int(seed)) if n * d % 2 == 0 and d < n else None
    elif tipo == "Erdős-Rényi":
        n = st.slider("Nodi", 2, 60, 20)
        p = st.slider("Probabilità di arco p", 0.0, 1.0, 0.15)
        G = grafo_erdos_renyi(n, p, seed=int(seed))
    else:
        n = st.slider("Nodi", 3, 60, 20)
        m = st.slider("Archi per nodo nuovo m", 1, 5, 2)
        G = grafo_barabasi_albert(n, m, seed=int(seed))

if G is None:
    st.error("Con un grafo regolare nodi × grado deve essere pari e il grado minore del numero di nodi.")
    st.stop()

# posizioni dei nodi: le stesse in tutte le schede
pos = POS_TRACCIA if tipo == "Traccia" else nx.spring_layout(G, seed=1)


def mostra(fig):
    """Mostra una figura e la chiude, per non accumularle in memoria a ogni riesecuzione."""
    st.pyplot(fig)
    plt.close(fig)


@st.cache_data(show_spinner="Calcolo dello Shapley value...",
               hash_funcs={nx.Graph: lambda g: (list(g.nodes), list(g.edges))})
def calcola_shapley(grafo: nx.Graph, nome_v: str, metodo: str, campioni: int, seed_mc: int) -> dict:
    """Shapley value con il metodo scelto; in cache perché l'esatto costa 2^n."""
    v = FUNZIONI[nome_v]
    if metodo == FORMULA:
        return shapley_formula(grafo, v)
    if metodo == ESATTO:
        return shapley_esatto(grafo, v)
    return shapley_monte_carlo(grafo, v, campioni=campioni, seed=seed_mc)


FORMULA, ESATTO, MONTE_CARLO = "Formula chiusa", "Esatto (2^n coalizioni)", "Monte Carlo"
MAX_NODI_APP = 20  # oltre, il calcolo esatto è troppo lento per una pagina interattiva

scheda_guida, scheda_verifica, scheda_1, scheda_2, scheda_3 = st.tabs([
    "Guida", "Verifica di un insieme", "Punto 1: gioco strategico",
    "Punto 2: Shapley value", "Punto 3: vendor"])

# --- guida ------------------------------------------------------------------------
with scheda_guida:
    colonna_guida, _ = st.columns([4, 1])  # righe non troppo lunghe da leggere
    with colonna_guida:
        for titolo_guida, testo_guida in GUIDA.items():
            st.subheader(titolo_guida)
            st.markdown(testo_guida)

# --- insieme da controllare ---------------------------------------------------
with scheda_verifica:
    default = sorted(S_TRACCIA) if tipo == "Traccia" else []
    S = set(st.multiselect("Nodi nel security set", sorted(G.nodes), default=default))

    colonna_grafo, colonna_verifica = st.columns([3, 2])
    with colonna_grafo:
        fig, ax = plt.subplots(figsize=(6, 6))
        disegna(G, S, pos=pos, ax=ax)
        mostra(fig)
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
with scheda_1:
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
    partenza = c3.radio("Partenza", ["Tutti fuori", "Tutti dentro", "Insieme della verifica"])
    s0 = {"Tutti fuori": None, "Tutti dentro": set(G.nodes), "Insieme della verifica": S}[partenza]

    # conta solo il rapporto c/α: si fissa α = 1 e si sceglie c
    c = st.slider("Costo c di entrare (con α = 1)", 0.05, 0.95, 0.5, step=0.05)

    risultato = ALGORITMI[nome_alg](G, s0=s0, seed=int(seed_alg), c=c, alfa=1.0)
    if risultato.convergenza:
        st.success(f"Convergenza raggiunta in {risultato.iterazioni} iterazioni: trovato un minimal security set "
                   f"di {len(risultato.insieme)} nodi: {sorted(risultato.insieme)}")
    else:
        st.error(f"Nessuna convergenza in {risultato.iterazioni} iterazioni")

    # scorrere le iterazioni, come nella figura della traccia
    k = st.slider("Iterazione", 0, risultato.iterazioni, risultato.iterazioni) if risultato.iterazioni else 0
    S_k = risultato.storia[k]
    colonna_figura, _ = st.columns([3, 2])  # figura grande come nelle altre schede
    with colonna_figura:
        fig, ax = plt.subplots(figsize=(6, 6))
        disegna(G, S_k, pos=pos, ax=ax, titolo=f"Iteration {k}: |S| = {len(S_k)}, "
                                      f"uncovered edges = {len(archi_scoperti(G, S_k))}")
        mostra(fig)

# --- punto 2: gioco coalizionale --------------------------------------------------
DESCRIZIONE_V = {
    "v_copertura": "1 se la coalizione è un security set, 0 altrimenti",
    "v_archi": "numero di archi coperti dalla coalizione",
    "v_protetti": "numero di nodi protetti dalla coalizione",
}
with scheda_2:
    st.header("Punto 2: gioco coalizionale")
    st.caption("Lo Shapley value misura quanto conta ogni nodo. Si aggiungono i nodi dal più "
               "importante finché tutti gli archi sono coperti, poi si tolgono i superflui.")
    c1, c2 = st.columns(2)
    nome_v = c1.selectbox("Characteristic function", list(FUNZIONI),
                          format_func=lambda nome: f"{nome}: {DESCRIZIONE_V[nome]}")
    metodi = []  # solo i metodi possibili per questa funzione e questo grafo
    if FUNZIONI[nome_v].formula is not None:
        metodi.append(FORMULA)
    if G.number_of_nodes() <= MAX_NODI_APP:
        metodi.append(ESATTO)
    metodi.append(MONTE_CARLO)
    metodo = c2.selectbox("Metodo di calcolo", metodi)
    campioni, seed_mc = 0, 0
    if metodo == MONTE_CARLO:
        campioni = c1.select_slider("Campioni", [10, 100, 1000, 5000], value=1000)
        seed_mc = int(c2.number_input("Seed del Monte Carlo", value=0, step=1))

    phi = calcola_shapley(G, nome_v, metodo, campioni, seed_mc)
    S_shapley = minimal_set_da_shapley(G, phi)
    st.success(f"Minimal security set dallo Shapley value, {len(S_shapley)} nodi: "
               f"{sorted(S_shapley)}")

    c1, c2 = st.columns([3, 2])
    with c1:
        fig, ax = plt.subplots(figsize=(6, 6))
        nodi = list(G.nodes)
        cerchi = nx.draw_networkx_nodes(
            G, pos, ax=ax, nodelist=nodi, node_color=[phi[i] for i in nodi], cmap="Blues",
            node_size=300, edgecolors=["red" if i in S_shapley else "black" for i in nodi],
            linewidths=[2.5 if i in S_shapley else 0.8 for i in nodi])
        nx.draw_networkx_edges(G, pos, ax=ax)
        # etichetta bianca sui nodi scuri, nera sui chiari
        meta = (min(phi.values()) + max(phi.values())) / 2
        for chiaro, colore in ((True, "black"), (False, "white")):
            nx.draw_networkx_labels(G, pos, {i: i for i in nodi if (phi[i] <= meta) == chiaro},
                                    font_size=8, font_color=colore, ax=ax)
        fig.colorbar(cerchi, ax=ax, label="Shapley value", shrink=0.7)
        ax.set_title("Red border = in the minimal set")
        ax.axis("off")
        mostra(fig)
    with c2:
        st.dataframe(pd.DataFrame({
            "nodo": nodi, "Shapley value": [round(phi[i], 4) for i in nodi],
            "grado": [G.degree(i) for i in nodi], "nel set": [i in S_shapley for i in nodi],
        }).sort_values("Shapley value", ascending=False), hide_index=True)

# --- punto 3: vendor ----------------------------------------------------------------
with scheda_3:
    st.header("Punto 3: assegnazione ai vendor")
    st.caption("Utility = λ · livello/10 + (1 − λ) · (1 − prezzo/budget) se il prezzo sta nel "
               "budget; chi resta senza vendor ha utility 0. Si massimizza la somma.")
    c1, c2, c3 = st.columns(3)
    origine = c1.radio("Giocatori", ["Minimal set del punto 1", "Minimal set del punto 2"])
    n_vendor = c2.slider("Numero di vendor", 1, 10, 5)
    seed_ist = c2.number_input("Seed di budget e vendor", value=0, step=1)
    lam = c3.slider("Peso della sicurezza λ", 0.0, 1.0, 0.5, step=0.05)
    limitati = c1.toggle("Articoli limitati")
    articoli = c3.slider("Articoli per vendor", 1, 10, 2, disabled=not limitati)

    giocatori = sorted(risultato.insieme if origine.endswith("1") else S_shapley)
    if not giocatori:
        st.info("Il minimal set è vuoto (grafo senza archi): non c'è nessuno da assegnare.")
        st.stop()
    istanza = genera_istanza(giocatori, n_vendor, seed=int(seed_ist))
    if limitati:
        istanza = istanza.con_capacita([articoli] * n_vendor)
    # senza capacità coincide con l'ottimo del caso 1
    assegnazione = assegna_capacita_limitata(istanza, lam)
    motivi = motivi_unmatched(istanza, assegnazione)
    welfare = social_welfare(istanza, assegnazione, lam)
    welfare_greedy = social_welfare(istanza, assegna_greedy(istanza, seed=0, lam=lam), lam)

    c1, c2, c3 = st.columns(3)
    c1.metric("Social welfare (ottimo)", f"{welfare:.2f}")
    c2.metric("Greedy in ordine casuale", f"{welfare_greedy:.2f}")
    c3.metric("Senza vendor", f"{len(motivi)} su {len(giocatori)}")

    c1, c2 = st.columns([3, 2])
    with c1:
        fig, ax = plt.subplots(figsize=(6, 6))
        tavolozza = plt.get_cmap("tab10")
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="lightgray")
        nx.draw_networkx_nodes(G, pos, ax=ax, node_color="white", edgecolors="lightgray",
                               nodelist=[i for i in G.nodes if i not in assegnazione], node_size=300)
        for k in [*range(n_vendor), None]:
            gruppo = [i for i in giocatori if assegnazione[i] == k]
            if gruppo:
                nx.draw_networkx_nodes(
                    G, pos, ax=ax, nodelist=gruppo, node_size=300, edgecolors="black",
                    node_color="white" if k is None else [tavolozza(k)],
                    label="unmatched" if k is None else f"vendor {k}")
        nx.draw_networkx_labels(G, pos, font_size=8, ax=ax)
        ax.legend(loc="best", fontsize=8, markerscale=0.5)
        ax.axis("off")
        mostra(fig)
    with c2:
        st.subheader("Vendor")
        venduti = [sum(1 for k in assegnazione.values() if k == v) for v in range(n_vendor)]
        st.dataframe(pd.DataFrame({
            "vendor": range(n_vendor), "prezzo": istanza.prezzo,
            "livello": istanza.livello, "venduti": venduti,
        }), hide_index=True)
    st.subheader("Giocatori")
    st.dataframe(pd.DataFrame([{
        "nodo": i, "budget": istanza.budget[i],
        "vendor": "nessuno" if k is None else str(k),
        "utility": 0.0 if k is None else round(
            utility(istanza.budget[i], istanza.prezzo[k], istanza.livello[k], lam), 3),
        "motivo se senza vendor": motivi.get(i, ""),
    } for i, k in assegnazione.items()]), hide_index=True)
