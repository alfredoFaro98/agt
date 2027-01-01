# Minimal Network Security Set con la teoria dei giochi

Progetto d'esame di Algorithmic Game Theory 2026/27, Alfredo Farò (Università della Calabria).

Nella cartella di consegna, accanto al codice, ci sono il report (`Report.pdf` in inglese,
`Report_IT.pdf` in italiano) e la presentazione in inglese (`Slides.pdf`).
La versione italiana delle slide resta nel repository come supporto allo studio.

Questo README descrive il repository completo, che conserva interfaccia e test.
La consegna compatta usa un [README di avvio dedicato](../documentazione/README_consegna.md)
e contiene soltanto i moduli operativi, gli esperimenti, risultati, figure e PDF.
App, test e `__init__.py` non vengono copiati nella consegna.

Un **network security set** è un insieme di nodi tale che ogni arco ha almeno un estremo
nell'insieme (un *vertex cover*); è **minimale** se togliendo un qualsiasi nodo smette di
esserlo. Il progetto lo cerca in tre modi:

1. **gioco strategico**: i nodi sono giocatori e i Pure Nash Equilibria sono i minimal set
   (Best Response Dynamics, Fictitious Play, Regret Matching);
2. **gioco coalizionale**: characteristic function e Shapley value (esatto e Monte Carlo);
3. **matching**: assegnazione dei nodi del minimal set ai vendor di servizi di sicurezza,
   massimizzando il social welfare, con capacità infinita e limitata.

Il modello considera grafi NetworkX semplici, non orientati e senza cappi.

## Struttura

| Percorso | Contenuto |
|---|---|
| `src/grafi.py` | grafo della traccia, generatori (regolare, Erdős-Rényi, Barabási-Albert), lettura SNAP, verifica di security set e minimalità, disegno |
| `src/strategico.py` | punto 1: payoff, best response, potenziale, PNE per forza bruta, BRD, Fictitious Play (con inerzia), Regret Matching |
| `src/coalizionale.py` | punto 2: tre characteristic function, Shapley esatto (2^n), formule chiuse per additività, Monte Carlo, minimal set dallo Shapley |
| `src/matching.py` | punto 3: istanze casuali, utility, caso 1 (articoli infiniti), caso 2 (capacità limitate, assegnamento ottimo), greedy di riferimento |
| `esperimenti.py` | rigenera risultati e figure (seed fissati), circa 1 minuto |
| `app/app.py` | interfaccia grafica Streamlit (extra): guida, verifica di un insieme, punti 1, 2 e 3 |
| `tests/` | 254 test automatici (`pytest`) |
| `results/`, `figure/` | tabelle e figure prodotte da `esperimenti.py` |

## Punto 1 in breve

Azioni: 1 = entro nel security set, 0 = resto fuori. Payoff con `0 < c < alfa`
(default `c = 0.5`, `alfa = 1`):

- chi entra paga `c`;
- chi resta fuori paga `alfa` per ogni vicino rimasto fuori (arco scoperto).

La best response è "entro se almeno un vicino è fuori, esco se sono tutti dentro":
i Pure Nash Equilibria sono **esattamente** i minimal network security set
(dimostrazione nella docstring di `src/strategico.py`, verifica per forza bruta in
`tests/test_strategico.py`). È un *exact potential game*, quindi un PNE esiste sempre.
Il flag `convergenza=True` certifica uno stato assorbente che è un PNE. La BRD
termina per la proprietà del potenziale; il successo degli altri metodi nei 240
esperimenti non è una garanzia generale di convergenza di Regret Matching ai PNE.
Al limite di iterazioni il calcolo può terminare con `convergenza=False`.
Risultati del confronto in `results/strategico_confronto.md`.

## Punto 2 in breve

Tre characteristic function (`src/coalizionale.py`), tutte massime esattamente sui security set:

- `V_COPERTURA`: 1 se la coalizione è un security set (simple game), senza formula chiusa;
- `V_ARCHI`: archi coperti; per additività (un gioco per arco) lo Shapley value è `grado / 2`;
- `V_PROTETTI`: nodi protetti secondo la definizione della traccia; per additività
  `phi_i = d_i/(d_i+1) + somma sui vicini j di 1/(d_j(d_j+1))`.

Shapley value esatto su tutte le 2^n coalizioni (fino a 22 nodi), con formula chiusa o
con Monte Carlo; `minimal_set_da_shapley` ne ricava sempre un minimal set, che è anche un
PNE del punto 1. Confronto con il punto 1 in `results/coalizionale_confronto.md`.

## Punto 3 in breve

I giocatori sono i nodi di un minimal set (quello della BRD). Budget in [1, 100]; ogni
vendor ha un prezzo in [1, 100] e un security level in [1, 10]; prezzo > budget = incompatibile.
Utility di una coppia compatibile: `0.5 * livello/10 + 0.5 * (1 - prezzo/budget)`; unmatched = 0.

- Caso 1 (articoli infiniti): ognuno prende il vendor compatibile migliore (`assegna_capacita_infinita`).
- Caso 2 (articoli limitati): assegnamento ottimo con capacità, risolto con
  `scipy.optimize.linear_sum_assignment` (`assegna_capacita_limitata`); verificato con la forza bruta.

Risultati in `results/matching_confronto.md` e `results/matching_capacita.csv`.

## Collegamento con traccia, slide e report

Le tre parti restano distinte: il punto 1 definisce incentivi e cerca un PNE;
il punto 2 usa contributi coalizionali per scegliere un insieme minimale;
il punto 3 assegna servizi all’insieme già fissato. Le slide principali per la
consegna sono in inglese. La versione per la discussione, con roadmap iniziale e
fascia che evidenzia il punto corrente, è in
[`documentazione/pdf/Slide_AGT_Discussione.pdf`](<../documentazione/pdf/[CONSEGNA] Slide_AGT_Discussione.pdf>)
nel repository. La [guida](../documentazione/slide/GUIDA_Discussione.md) propone
una prova da 9:35 ancora da cronometrare.

Gli esperimenti usano un grafo per famiglia e 20 seed delle dinamiche. Per
`v_archi` lo Shapley equivale a metà del grado: la potatura garantisce la
minimalità, mentre la classifica influenza quale insieme si ottiene. Nel punto 3
sono ammessi nodi unmatched. Se soltanto i nodi serviti ricevono protezione,
un sottoinsieme proprio del set minimale non copre più la rete.

## Installazione

Sviluppato e testato con Python 3.14 (su un secondo PC anche con Python 3.13). Dalla cartella `progetto`:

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

from src.strategico import best_response_dynamics, fictitious_play, regret_matching

r = best_response_dynamics(G, seed=0)    # parte da tutti fuori, come la figura
r.convergenza, r.iterazioni, r.insieme    # True, 2, frozenset({...})
r.storia                                 # insieme dopo ogni iterazione (storia[0] = partenza)
fictitious_play(G, seed=0, inerzia=0.5)  # stessi campi; anche r.extra["credenze"]
regret_matching(G, seed=0)               # stessi campi; anche r.extra["rimpianti"]

from src.coalizionale import (V_ARCHI, V_COPERTURA, minimal_set_da_shapley,
                              shapley_esatto, shapley_formula, shapley_monte_carlo)

phi = shapley_esatto(G, V_COPERTURA)               # 2^20 coalizioni, circa 1 s
phi = shapley_monte_carlo(G, V_COPERTURA, 1000, seed=0)
phi = shapley_formula(G, V_ARCHI)                  # grado / 2, su qualsiasi grafo
minimal_set_da_shapley(G, phi)                     # un minimal set (e un PNE)

from src.matching import (assegna_capacita_infinita, assegna_capacita_limitata,
                          genera_istanza, social_welfare)

S = best_response_dynamics(G, seed=0).insieme
ist = genera_istanza(S, n_vendor=5, seed=0, capacita_max=3)   # capacita_max=None: infiniti
a = assegna_capacita_limitata(ist)       # giocatore -> vendor (None = unmatched)
social_welfare(ist, a)
```
