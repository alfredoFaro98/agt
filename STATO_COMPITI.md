# Stato dei compiti: progetto d'esame AGT 2026/27

Ultimo aggiornamento: 25 dicembre 2026. Il punto 1 (gioco strategico) è completo: codice, dimostrazione, test ed esperimenti (commit `b7ea0e7`).
Legenda: ✅ fatto · 🟡 in parte · ⬜ da fare.

**Scadenza:** appello di gennaio 2027, **data esatta da fissare** (nel Gantt il 26/1 è solo un segnaposto).
**Traccia:** `documentazione/pdf/traccia-progetto.pdf` (traduzione evidenziata), `documentazione/pdf/traccia-metafora.pdf` (spiegata con una metafora).
**Regola:** a fine di ogni lavoro si aggiorna questo file, si mostra la tabella all'utente e si fa il push.

Una riga per ogni consegna della traccia (le frasi con lo sfondo giallo nella traduzione evidenziata), nell'ordine.

## Punto 1: gioco strategico (`progetto/src/strategico.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| S1 | *Definire un gioco* in cui i nodi sono i giocatori e i PNE sono i minimal NSS | Azioni 0/1. Dimostrato PNE ⇔ minimal NSS e verificato per forza bruta su 9 grafi | `src/strategico.py` (docstring), `tests/test_strategico.py` | ✅ |
| S2 | *Definire una struttura dei payoff* che porti ad auto-organizzarsi | Entrare costa c, restare fuori costa α per ogni vicino fuori, con 0 < c < α. È un exact potential game | `src/strategico.py` | ✅ |
| S3 | *Trovare un Pure Nash Equilibrium* | Esiste sempre (massimo del potenziale) e lo trovano tutti e tre gli algoritmi | `figure/brd_traccia.png` | ✅ |
| S4 | BRD, Fictitious Play e Regret Matching devono convergere a un equilibrio puro | Tutti e tre, con arresto esatto. Il FP classico oscilla, quindi si usa il FP con inerzia. 240 convergenze su 240 | `src/strategico.py`, `esperimenti.py` | ✅ |
| S5 | *Confrontare i tre algoritmi e i loro output* | Tabella con 20 seed su 4 classi di grafi. La BRD è la più veloce; FP e RM trovano insiemi più piccoli (−11% su BA) | `results/strategico_confronto.md`, `figure/strategico_*.png` | ✅ (discussione da scrivere nel report) |

## Punto 2: gioco coalizionale (`progetto/src/coalizionale.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| C1 | *Definire un gioco coalizionale* che codifichi il problema del NSS | Solo lo scheletro del modulo | `src/coalizionale.py` | ⬜ |
| C2 | *Definire una characteristic function* che dica se una coalizione è un NSS o quanto ne è lontana | | | ⬜ |
| C3 | *Esplorare diverse characteristic function*, ricordando che lo Shapley value è additivo | | | ⬜ |
| C4 | *Calcolare lo Shapley value* o una sua approssimazione con Monte Carlo sampling | | | ⬜ |
| C5 | *Usare lo Shapley value per ottenere un minimal NSS* | | | ⬜ |
| C6 | *Confrontare approcci e soluzioni* strategici e coalizionali | | | ⬜ |

## Punto 3: assegnazione ai vendor (`progetto/src/matching.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| M1 | Budget casuali in [1, 100]; per ogni vendor prezzo in [1, 100] e security level in [1, 10] | Solo lo scheletro del modulo | `src/matching.py` | ⬜ |
| M2 | *Definire una utility* con prezzo rispetto al budget (prezzo > budget = incompatibile) e security level | | | ⬜ |
| M3 | *Massimizzare il social welfare* (somma delle utility) | | | ⬜ |
| M4 | Caso 1: vendor con un numero infinito di articoli | | | ⬜ |
| M5 | Caso 2: vendor con un numero limitato di articoli | | | ⬜ |
| M6 | Ammessi agenti unmatched (budget incompatibile o capacità esaurita) | | | ⬜ |

## Osservazioni della traccia: consegne trasversali

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| R1 | Codice che funziona su *qualsiasi* grafo NetworkX | Grafi e punto 1 sì; mancano i punti 2-3 | `progetto/src/` | 🟡 |
| R2 | *Provare su diverse classi di reti*: regolari, Erdős-Rényi, Barabási-Albert | Generatori e confronto del punto 1 fatti; mancano i punti 2-3 | `src/grafi.py`, `esperimenti.py` | 🟡 |
| R3 | *Preparare un report* con scelte di design e modellazione e soluzione implementata | Materiale pronto per il punto 1: dimostrazione e risultati in docstring e diario | `Report.pdf` (da creare) | ⬜ |
| R4 | *Presentazione di 10 minuti*: problema, modellazione, soluzioni con esperimenti, estensioni | Stile deciso: beamer Madrid blu/bianco come in NAI | `Slides.pdf` (da creare) | ⬜ |

## Fuori dalla traccia: consegna ed extra

| # | Cosa | Stato | Fatto |
|---|---|---|---|
| X1 | Fissare la data vera di consegna e ripianificare il Gantt | Siamo circa due settimane indietro rispetto al piano | ⬜ |
| X2 | Reti reali SNAP (la traccia dice "potete": facoltativo) | `leggi_edgelist` pronta, nessuna rete scaricata | ⬜ |
| X3 | Interfaccia Streamlit (extra) | Scelta del grafo, verifica di un insieme, punto 1 con slider | 🟡 |
| X4 | Lingua di report e slide (inglese, italiano o entrambe) | Da decidere | ⬜ |
| X5 | Zip di consegna `Alfredo_Faro_AGT_Project.zip` | Struttura proposta nel diario (step 7) | ⬜ |
