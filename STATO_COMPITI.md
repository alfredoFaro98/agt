# Stato dei compiti: progetto d'esame AGT 2026/27

Ultimo aggiornamento: 1 gennaio 2027. Punti 1, 2 e 3 completi (codice, 254 test ed esperimenti). Presentazione per la discussione in inglese e supporto italiano: 13 slide (12 di contenuto e saluto finale) con tre grafici, roadmap iniziale e fascia con punto corrente. Report revisionato e allineato: 13 pagine EN e IT, copertina e indice inclusi. Resta la prova cronometrata; cartella e ZIP compatti sono rigenerati e collaudati.
Legenda: ✅ fatto · 🟡 in parte · ⬜ da fare.

**Scadenza: consegna il 3 gennaio 2027.** Piano: report scritto il 26/12, 27-28/12 di margine, revisione del report 29/12, revisione delle slide e prova 30-31/12, zip 1/1, margine 2/1 (`pianificazione.gan`).
**Traccia:** `documentazione/pdf/traccia-progetto.pdf` (traduzione evidenziata), `documentazione/pdf/traccia-metafora.pdf` (spiegata con una metafora).
**Regola:** a fine di ogni lavoro si aggiorna questo file, si mostra la tabella all'utente e si fa il push.

Una riga per ogni consegna della traccia (le frasi con lo sfondo giallo nella traduzione evidenziata), nell'ordine.
**Solo l'obbligatorio** (25/12): niente righe per ciò che la traccia permette ma non chiede. Extra tenuti per scelta dell'utente: l'interfaccia Streamlit (X2), completata il 25/12, e il video di ripasso (X5), chiesto il 26/12.

## Punto 1: gioco strategico (`progetto/src/strategico.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| S1 | *Definire un gioco* in cui i nodi sono i giocatori e i PNE sono i minimal NSS | Azioni 0/1. Dimostrato PNE ⇔ minimal NSS e verificato per forza bruta su 9 grafi | `src/strategico.py` (docstring), `tests/test_strategico.py` | ✅ |
| S2 | *Definire una struttura dei payoff* che porti ad auto-organizzarsi | Entrare costa c, restare fuori costa α per ogni vicino fuori, con 0 < c < α. È un exact potential game | `src/strategico.py` | ✅ |
| S3 | *Trovare un Pure Nash Equilibrium* | Esiste sempre (massimo del potenziale). Lo trovano BRD, Fictitious Play e Regret Matching, gli algoritmi nominati dalla traccia: 240 convergenze su 240. Il FP classico oscilla, quindi si usa il FP con inerzia | `src/strategico.py`, `figure/brd_traccia.png` | ✅ |
| S4 | *Valutate di confrontare* i tre algoritmi e i loro output (suggerito dalla traccia) | Tabella con 20 seed su 4 classi di grafi. La BRD è la più veloce; FP e RM trovano insiemi più piccoli (−11% su BA) | `results/strategico_confronto.md`, `figure/strategico_*.png`, report §2.4 | ✅ |

## Punto 2: gioco coalizionale (`progetto/src/coalizionale.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| C1 | *Definire un gioco coalizionale* che codifichi il problema del NSS | Giocatori = nodi, coalizione = insieme di nodi; tre characteristic function | `src/coalizionale.py` | ✅ |
| C2 | *Definire una characteristic function* che dica se una coalizione è un NSS o quanto ne è lontana | `v_copertura` (1 se NSS), `v_archi` (archi coperti: \|E\| − v = archi scoperti), `v_protetti` (nodi protetti, definizione della traccia). Tutte massime solo sui NSS (testato) | `src/coalizionale.py` | ✅ |
| C3 | *Esplorare diverse characteristic function*, ricordando che lo Shapley value è additivo | Tre funzioni; per additività formule chiuse esatte per `v_archi` (d/2) e `v_protetti`; `somma()` per le combinazioni, additività testata | `src/coalizionale.py` (docstring), `tests/test_coalizionale.py` | ✅ |
| C4 | *Calcolare lo Shapley value* o una sua approssimazione con Monte Carlo sampling | Esatto su 2^n coalizioni (traccia: 2^20 in ~1 s), formule chiuse, Monte Carlo con errore ∝ 1/√N; tutto verificato contro la definizione | `results/coalizionale_traccia.md`, `figure/coalizionale_monte_carlo.png` | ✅ |
| C5 | *Usare lo Shapley value per ottenere un minimal NSS* | Costruzione per φ decrescente + potatura per φ crescente: sempre minimale, quindi anche un PNE del punto 1 | `minimal_set_da_shapley`, `figure/coalizionale_traccia.png` | ✅ |
| C6 | *Confrontare approcci e soluzioni* strategici e coalizionali | 4 classi di grafi: su ER e BA lo Shapley value dà insiemi come il FP (55, 45), molto più piccoli di BRD e ordine casuale; nei grafi regolari le due formule chiuse sono costanti | `results/coalizionale_confronto.md`, `figure/coalizionale_confronto.png`, report §3.5 | ✅ |

## Punto 3: assegnazione ai vendor (`progetto/src/matching.py`)

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| M1 | Budget casuali in [1, 100]; per ogni vendor prezzo in [1, 100] e security level in [1, 10] | `genera_istanza` con seed; giocatori = minimal set della BRD; 5 vendor; capacità casuali o fissate | `src/matching.py` | ✅ |
| M2 | *Definire una utility* con prezzo rispetto al budget (prezzo > budget = incompatibile) e security level | u = 0.5·livello/10 + 0.5·(1 − prezzo/budget) se prezzo ≤ budget; sempre > 0 per le coppie compatibili, unmatched = 0 | `src/matching.py` (docstring) | ✅ |
| M3 | *Massimizzare il social welfare* (somma delle utility) | Ottimo esatto in entrambi i casi, verificato con la forza bruta; greedy in ordine casuale come riferimento (circa il 90% dell'ottimo) | `src/matching.py`, `tests/test_matching.py` | ✅ |
| M4 | Caso 1: vendor con un numero infinito di articoli | Welfare separabile: ognuno prende il vendor compatibile migliore; unmatched solo per budget | `results/matching_confronto.md`, `figure/matching_traccia.png` | ✅ |
| M5 | Caso 2: vendor con un numero limitato di articoli | b-matching di peso massimo = assegnamento con capacità. Anche con più articoli che giocatori il welfare resta circa all'80%; gli esclusi per capacità hanno budget medio 34 contro 73.5 | `results/matching_*.md`, `figure/matching_capacita.png` | ✅ |

Nota (non è una consegna): nei casi M4-M5 la traccia ammette agenti unmatched, per budget incompatibile o per capacità esaurita.

## Osservazioni della traccia: consegne trasversali

| # | Consegna della traccia | Cosa abbiamo fatto | Dove | Fatto |
|---|---|---|---|---|
| R1 | Codice che funziona su *qualsiasi* grafo NetworkX | Ipotesi esplicitate: nx.Graph semplice, non orientato, senza cappi; gli altri input sono rifiutati da `controlla_grafo` con un messaggio chiaro; esempio per una rete propria nel README di consegna; 254 test delle proprietà implementate | `progetto/src/`, `progetto/tests/` | ✅ |
| R2 | *Provare su diverse classi di reti*: regolari, Erdős-Rényi, Barabási-Albert | Un grafo per famiglia (oltre alla traccia), 20 seed delle dinamiche: distinzione esplicita rispetto a più esemplari di rete | `esperimenti.py`, `results/`, report §1 | ✅ |
| R3 | *Preparare un report* con scelte di design e modellazione e soluzione implementata | Revisionato EN+IT: 13 pagine EN e IT, 0 overfull. Mappa della traccia, tre punti allineati alle slide, garanzie e risultati empirici distinti, Shapley ed efficienza, budget/capacità e copertura dopo gli acquisti | `documentazione/report/`, `documentazione/pdf/[CONSEGNA] Report_AGT*.pdf` | ✅ |
| R4 | *Presentazione di 10 minuti*: problema, modellazione, soluzioni con esperimenti, estensioni | Versione per discussione EN+IT pronta e controllata: 13 slide (12 di contenuto e saluto finale) con grafici Monte Carlo/confronto/capacità, slide 2 con la traccia e fascia dei punti 1/2/3. Inglese principale per la consegna. Resta la prova cronometrata (obiettivo 9:35, ancora da provare) | `documentazione/slide/`, `documentazione/pdf/[CONSEGNA] Slide_AGT_Discussione.pdf` | 🟡 |

## Fuori dalla traccia: consegna ed extra

| # | Cosa | Stato | Fatto |
|---|---|---|---|
| X1 | Data di consegna e Gantt | **3 gennaio 2027** (comunicata il 25/12); Gantt ripianificato: report 26-29/12, slide 30-31/12, zip 1/1, margine 2/1 | ✅ |
| X2 | Interfaccia Streamlit (extra scelto dall'utente) | Completa e conservata solo nel repository, esclusa dalla consegna: scelta del grafo e cinque schede (guida al progetto, verifica di un insieme, punto 1, punto 2, punto 3). Avvio da `progetto/`: `streamlit run app/app.py` | ✅ |
| X3 | Lingua di slide e report | Inglese principale per la consegna delle slide (confermato il 1/1); italiano come supporto allo studio. Report disponibile in entrambe le lingue | ✅ |
| X4 | Zip di consegna `Alfredo_Faro_AGT_Project.zip` | Rigenerati cartella e ZIP compatti (35 file): esclusi app, test, `__init__.py`, cache e dipendenze di sviluppo. README dedicato con avvio da `esperimenti.py`; collaudo dalla copia estratta. Generazione con `python prepara_consegna.py` o `sh prepara_consegna.sh` | ✅ |
| X5 | Video animato di ripasso (extra, solo per l'utente: fuori dallo zip) | Completo: cinque puntate con i dati dal codice vero, da vedere in ordine. 1 la storia (problema e punto 1 da zero), 2 la BRD nodo per nodo (più tecnica), 3 i tre algoritmi, 4 il punto 2, 5 il punto 3 e riassunto. Ogni video ha introduzione e conclusione collegate alle altre (lo stack a cinque piani, 27/12) e dice a quale richiesta della traccia risponde: frase vera all'inizio, etichetta durante il video, spunta con la risposta alla fine. Senza audio. Tabella video → traccia → codice in `VIDEO_E_TRACCIA.md`. Sorgenti in `video/`, MP4 in `D:/Manim/video/` | ✅ |
| X6 | Slide di studio sul codice (extra, solo per l'utente: fuori dallo zip) | In italiano, pezzo per pezzo: idea, codice, figura e riquadro «Perché è necessaria». Pronte `grafi.py` (20 slide) e `strategico.py` (37, riscritte il 28/12: tutto il codice riga per riga, esecuzione passo passo, esercizi). In più `slide-algoritmi.pdf` (16 slide, 28/12): BRD, Fictitious Play e Regret Matching a confronto su tre nodi in fila, con tutti i conti e un quiz. `coalizionale.py` (41 slide, 29/12): stesso metodo, con lo Shapley value fatto a mano su tre nodi, le maschere di bit spiegate da zero, esercizi e domande del prof. Codice ed esempi sono controllati a ogni compilazione. Manca `matching.py`. Sorgenti in `documentazione/studio/`, PDF `slide-grafi.pdf`, `slide-strategico.pdf` e `slide-coalizionale.pdf` | 🟡 |
| X7 | Guida per avviare il progetto dal Desktop (extra, solo per l'utente: fuori dallo zip) | 8 slide in italiano: terminale, installazione, app, test, esperimenti, problemi comuni. Comandi provati da zero su una copia della consegna. PDF `documentazione/pdf/slide-avvio.pdf` | ✅ |
| X8 | Versione alternativa delle slide per il confronto (1/1) | Completa EN+IT: 13 slide (12 di contenuto e saluto finale) con grafici Monte Carlo/confronto/capacità, roadmap della traccia, fascia dei punti, note orali e guida aggiornate. Inglese marcato [CONSEGNA], italiano [STUDIO], originali [ARCHIVIO]; report e spiegazioni allineati alla nuova versione | ✅ |
