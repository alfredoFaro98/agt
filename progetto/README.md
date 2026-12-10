# Minimal Network Security Set con la teoria dei giochi

Progetto d'esame di Algorithmic Game Theory 2026/27. Traccia tradotta e spiegata in
`../documentazione/pdf/traccia-progetto.pdf` e `../documentazione/pdf/traccia-metafora.pdf`.

Un **network security set** è un insieme di nodi tale che ogni arco ha almeno un estremo
nell'insieme (un *vertex cover*); è **minimale** se togliendo un qualsiasi nodo smette di
esserlo. Il progetto lo cerca in tre modi:

1. **gioco strategico**: i nodi sono giocatori e i Pure Nash Equilibria sono i minimal set
   (Best Response Dynamics, Fictitious Play, Regret Matching);
2. **gioco coalizionale**: characteristic function e Shapley value (esatto e Monte Carlo);
3. **matching**: assegnazione dei nodi del minimal set ai vendor di servizi di sicurezza,
   massimizzando il social welfare, con capacità infinita e limitata.

Il codice funziona su qualsiasi grafo NetworkX non orientato.

## Struttura

| Percorso | Contenuto | Stato |
|---|---|---|
| `src/grafi.py` | grafo della traccia, generatori (regolare, Erdős-Rényi, Barabási-Albert), lettura SNAP, verifica di security set e minimalità, disegno | fatto |
| `src/strategico.py` | punto 1: payoff, best response, i tre algoritmi | da fare (fase 2) |
| `src/coalizionale.py` | punto 2: characteristic function, Shapley esatto e Monte Carlo | da fare (fase 3) |
| `src/matching.py` | punto 3: utility, assegnazione ai vendor | da fare (fase 4) |
| `esperimenti.py` | rigenera risultati e figure (seed fissati) | avviato |
| `app/app.py` | interfaccia grafica Streamlit (extra) | avviato |
| `tests/` | test automatici (`pytest`) | `test_grafi.py` |
| `results/`, `figure/` | output di `esperimenti.py` | |
| `data/` | reti reali (SNAP) usate negli esperimenti | |

## Installazione

Sviluppato e testato con Python 3.14. Dalla cartella `progetto`:

```bash
python -m venv .venv
# Windows:          .venv\Scripts\activate
# Linux / macOS:    source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Uso

```bash
pytest                       # test automatici
python esperimenti.py        # risultati in results/, figure in figure/
streamlit run app/app.py     # interfaccia grafica nel browser
```

## Uso come libreria

```python
from src.grafi import grafo_traccia, S_TRACCIA, is_minimal

G = grafo_traccia()               # 20 nodi, 30 archi, 3-regolare
is_minimal(G, S_TRACCIA)          # True: l'insieme rosso della figura
```
