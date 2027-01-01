# Diario del progetto AGT 2026/27

Registro di tutti gli step del lavoro sul progetto d'esame, in ordine cronologico.
Per ogni step: cosa è stato chiesto, cosa è stato fatto, dove si trova il risultato.

---

## 2026-12-10

### 1. Traduzione italiana della traccia
- **Richiesta:** tradurre `AGT_Project_2026.pdf` parola per parola in italiano, tenendo in inglese i termini tecnici.
- **Fatto:**
  - sorgente [documentazione/traccia-progetto.tex](documentazione/traccia-progetto.tex), PDF in [documentazione/pdf/traccia-progetto.pdf](documentazione/pdf/traccia-progetto.pdf);
  - figure estratte dall'originale con `pdfimages` in [documentazione/figure-progetto/](documentazione/figure-progetto/);
  - termini tecnici lasciati in inglese; dove esiste un equivalente italiano diffuso, l'originale è tra parentesi in corsivo;
  - corrette due sviste dell'originale: una parentesi non chiusa (punto 1) e la concordanza "Equilibria … corresponds";
  - `traccia-progetto` aggiunto ai documenti compilati di default da [documentazione/compila.ps1](documentazione/compila.ps1).
- **Osservazione emersa:** il network security set è un **vertex cover** (ogni arco ha almeno un estremo nell'insieme). La traccia chiede un vertex cover *minimale per inclusione*, non *minimo*.

### 2. Commit e push
- Commit `c0b30b5` su `main`, push su `origin`.
- `AGT_Project_2026.pdf` (materiale del docente) è rimasto fuori dal repository, come da `.gitignore`.

### 3. Creazione del diario
- Creato questo file per tenere traccia di tutti gli step.

### 4. Evidenziazione dei termini chiave nella traccia
- **Richiesta:** evidenziare nel PDF tradotto termini chiave, keyword ed espressioni tecniche con colori diversi, **senza cambiare il testo**.
- **Decisione** (l'utente ha lasciato la scelta a Claude): termini in grassetto colorato, un colore per argomento, tutte le occorrenze; le consegne con lo sfondo giallo da evidenziatore; legenda in cima; grassetti e sottolineature dell'originale mantenuti.

  | Colore | Gruppo | Macro LaTeX |
  |---|---|---|
  | rosso | il problema (network security set, minimal set, …) | `\tP` |
  | blu | giochi strategici (Pure Nash Equilibrium, payoff, Fictitious Play, …) | `\tS` |
  | verde | giochi coalizionali (characteristic function, Shapley value, Monte Carlo, …) | `\tC` |
  | arancio | matching e welfare (planner, vendor, budget, utility, social welfare, …) | `\tM` |
  | viola | grafi e implementazione (edge, vicini, NetworkX, Erdős-Rényi, Barabasi-Albert, …) | `\tG` |
  | sfondo giallo | consegne: cosa fare o produrre (definire il gioco, trovare un PNE, report, presentazione, …) | `\consegna` |

- **Verifica:** il testo estratto dal PDF prima e dopo è identico parola per parola (unica aggiunta: la legenda); nessuna riga fuori margine.
- **File:** [documentazione/traccia-progetto.tex](documentazione/traccia-progetto.tex), [documentazione/pdf/traccia-progetto.pdf](documentazione/pdf/traccia-progetto.pdf).

### 5. Diagramma di Gantt
- **Richiesta:** un file Gantt per tenere traccia della programmazione e dei progressi giorno per giorno (sull'altro PC l'utente usava un programma che apriva file "tipo .gantt").
- **Fatto:** [pianificazione.gan](pianificazione.gan), formato **GanttProject** (gratuito; su questo PC non è installato, disponibile via `winget install GanttProject.GanttProject`).
  - Tutti i giorni lavorativi, vacanze di Natale incluse; fasi in sequenza con dipendenze, colori come nella traccia evidenziata.
  - Fasi: 0 preparazione traccia (fatta) · 1 analisi e impianto del codice (11–14/12) · 2 gioco strategico (15–22/12) · 3 gioco coalizionale (23–31/12) · 4 matching con i vendor (2–8/1) · 5 esperimenti sui grafi (9–13/1) · 6 report (14–20/1) · 7 presentazione (21–24/1) · appello (26/1, **data segnaposto**).
- **Come si usa:** a fine giornata si aggiorna la % di completamento dei task e si annotano i dettagli qui nel diario.
- **Aggiornamento (stesso giorno):** nella fase 0 del Gantt c'è il resoconto della giornata (note del task); aggiunti i task "Traccia raccontata con una metafora" e "Definizione del contenuto dello zip finale", e la fase **8. Pacchetto di consegna (zip)** il 25/1, prima dell'appello.

### 6. Traccia raccontata con una metafora
- **Richiesta:** un altro PDF con una versione "metaforizzata" della traccia, per capirla meglio.
- **Fatto:** [documentazione/traccia-metafora.tex](documentazione/traccia-metafora.tex) → [documentazione/pdf/traccia-metafora.pdf](documentazione/pdf/traccia-metafora.pdf), 7 pagine.
  - Metafora: la rete è una **città**, i nodi sono **incroci**, gli archi **strade**, il network security set è una disposizione di **guardie** che sorveglia tutte le strade; minimale = nessuna guardia superflua.
  - Punto 1: ogni incrocio decide da solo (payoff = regole su costi e guadagni, PNE = nessuno vuole cambiare idea da solo; BRD / Fictitious Play / Regret Matching spiegati come "cosa fanno adesso / in media / quanto mi sono pentito"). La figura delle iterazioni è raccontata turno per turno (al turno 2 l'incrocio 12 manda a casa la guardia).
  - Punto 2: comitato di quartiere (characteristic function = giudice, Shapley value = classifica di merito sugli ordini di entrata, additività, Monte Carlo).
  - Punto 3: l'assessore (planner) compra gli impianti dai negozi (vendor): budget, prezzo, security level, utility, social welfare, scorte limitate, unmatched.
  - Ogni sezione si apre con il passo della traccia tradotta che spiega; i suggerimenti che non sono nella traccia stanno in riquadri "Un'idea possibile (non è nella traccia)"; riquadro "minimale ≠ minimo"; dizionario finale metafora → termine tecnico.
- **Struttura:** pacchetti, colori e macro comuni alle due tracce spostati in [documentazione/preambolo-traccia.tex](documentazione/preambolo-traccia.tex); ricontrollato che il testo di `traccia-progetto.pdf` sia rimasto identico. `traccia-metafora` aggiunto ai documenti compilati di default.

### 7. Contenuto dello zip finale *(in discussione)*
- **Richiesta:** capire oggi che cosa conterrà lo zip di consegna; le slide, se presenti, in **beamer blu e bianco come nei progetti NAI**; aggiungere altro materiale utile.
- **Riferimento trovato:** i progetti NAI (`Desktop/NAI`) usano il tema beamer **Madrid** (`tema_slide.tex` + `stile_comune.tex`, 16:9) e una cartella `CONSEGNA/Alfredo_Faro_LLM_Project2/` con Report.pdf, Slides.pdf, README, requirements, codice, dati, risultati, figure.
- **Proposta** (`Alfredo_Faro_AGT_Project.zip`):
  ```
  Alfredo_Faro_AGT_Project/
  ├── Report.pdf            relazione: scelte di design e modellazione, soluzioni, esperimenti
  ├── Slides.pdf            presentazione di 10 minuti, beamer Madrid blu/bianco
  ├── README.md             installazione, struttura, un comando per ogni esperimento
  ├── requirements.txt      networkx, numpy, matplotlib, pandas (versioni fissate)
  ├── src/                  codice: funziona su qualsiasi grafo NetworkX
  │   ├── grafi.py          generatori (regolare, Erdős-Rényi, Barabási-Albert), caricamento SNAP,
  │   │                     verifica di network security set e minimalità, disegno
  │   ├── strategico.py     gioco e payoff; Best Response Dynamics, Fictitious Play, Regret Matching
  │   ├── coalizionale.py   characteristic function; Shapley esatto e Monte Carlo; da Shapley a minimal NSS
  │   └── matching.py       budget/prezzi/security level, utility, capacità infinita e limitata
  ├── esperimenti.py        rigenera tutti i risultati e le figure (seed fissati)
  ├── app/                  interfaccia grafica Streamlit (extra, aggiunta allo step 11)
  ├── demo.ipynb            percorso guidato sul grafo della traccia
  ├── tests/                controlli automatici (ogni output è un NSS minimale; PNE = minimal NSS
  │                         verificato per forza bruta sui grafi piccoli)
  ├── results/              tabelle CSV/MD dei confronti
  ├── figure/               grafi colorati, convergenza degli algoritmi, animazioni GIF della BRD
  └── data/                 grafi usati (le reti SNAP piccole, o lo script per scaricarle)
  ```
- **Da decidere:** lingua di report e slide (inglese, italiano o entrambe, come per CCN+); se includere notebook e GIF.

### 8. Commit e push
- Commit `96bd555` su `main`, push su `origin`: diario, Gantt, traccia evidenziata, traccia con la metafora, preambolo comune.
- `AGT_Project_2026.pdf` resta fuori dal repository (materiale del docente).

### 9. Guida a NetworkX da zero
- **Richiesta:** un file che spieghi bene, partendo da zero, come è costruito un grafo NetworkX.
- **Fatto:** [documentazione/guida-networkx.tex](documentazione/guida-networkx.tex) → [documentazione/pdf/guida-networkx.pdf](documentazione/pdf/guida-networkx.pdf), 9 pagine:
  1. che cos'è un grafo (nodi, archi, vicini, grado, non orientato);
  2. che cos'è NetworkX e come si importa;
  3. costruire un grafo passo per passo (`add_node`, `add_edge`, `add_edges_from`; i nodi mancanti vengono creati);
  4. **com'è fatto dentro: un dizionario di dizionari** (`G.adj`; ogni arco compare due volte; `G.graph`, `G.nodes`, `G.adj`);
  5. attributi di grafo, nodi e archi (es. `budget` del punto 3);
  6. interrogare il grafo, le "viste", la trappola del modificare il grafo mentre lo si scorre;
  7. **il grafo della traccia ricostruito dalla figura** (20 nodi, 30 archi, 3-regolare), `is_security_set` e `is_minimal`, disegno con le posizioni della figura e con `spring_layout`;
  8. generatori: regolare, Erdős-Rényi, Barabási-Albert, ruolo del `seed`, nodi isolati;
  9. leggere i file SNAP (`nodetype=int`, grafi orientati, cappi);
  10. promemoria dei comandi.
- **Verifica:** ogni frammento e ogni output vengono da [documentazione/esempi/networkx-guida.py](documentazione/esempi/networkx-guida.py), che li esegue con NetworkX 3.7 e li controlla con degli assert; le figure in [documentazione/figure-networkx/](documentazione/figure-networkx/) sono generate dallo stesso script.
- **Risultato utile per il progetto:** il grafo ricostruito è 3-regolare come dice la traccia e l'insieme rosso della figura risulta un minimal network security set: la lista `ARCHI_TRACCIA` è affidabile e sarà il primo caso di test.
- Gantt: task "Guida a NetworkX da zero" (100%) nella giornata del 10/12; il task "Struttura del codice e generatori di grafi" risulta avviato (25%).

### 10. Traccia originale fuori dal repository
- **Richiesta:** caricare `AGT_Project_2026.pdf` su GitHub per averlo anche sull'altra macchina.
- **Emerso:** il repository `alfredoFaro98/agt` è **pubblico**; caricarlo avrebbe pubblicato la traccia del docente (traduzione e figure estratte sono già nei commit di oggi).
- **Decisione:** per ora il PDF originale non si carica; resta solo in locale. Alternativa per il futuro: rendere privato il repository e poi caricarlo.

### 11. Interfaccia grafica
- **Richiesta:** il risultato finale può essere anche un'interfaccia grafica? → sì, da aggiungere.
- **Decisione:** interfaccia **Streamlit** (pagina web locale in Python) come **extra**, non richiesto dalla traccia. Regole: tutta la logica resta in `src/`, l'interfaccia la chiama soltanto; si completa solo se c'è tempo, senza spostare le altre attività; per la presentazione si tiene una GIF di riserva.
- Gantt: fase **5b. Interfaccia grafica Streamlit (opzionale)**, 14–16/1, senza dipendenze. Zip: cartella `app/` (aggiunta alla proposta dello step 7).

### 12. Cartella del codice e ambiente Python
- **Richiesta:** preparare la cartella del codice e l'ambiente con le librerie.
- **Fatto:** cartella [progetto/](progetto/), con la struttura dello zip finale:
  - [src/grafi.py](progetto/src/grafi.py) **implementato**: grafo della traccia (`ARCHI_TRACCIA`, `POS_TRACCIA`, `S_TRACCIA`), generatori regolare / Erdős-Rényi / Barabási-Albert, lettura SNAP (`leggi_edgelist`: nodi interi, non orientato, senza cappi), `is_security_set`, `is_minimal`, `nodi_superflui`, `archi_scoperti`, `disegna`;
  - `src/strategico.py`, `src/coalizionale.py`, `src/matching.py`: **scheletri** con le funzioni previste e la fase del Gantt in cui si scrivono;
  - [tests/test_grafi.py](progetto/tests/test_grafi.py): tra l'altro verifica che `is_minimal` coincida con la definizione della traccia su **tutti** i sottoinsiemi di sei grafi piccoli;
  - [esperimenti.py](progetto/esperimenti.py) (per ora: verifica e figura del grafo della traccia), [app/app.py](progetto/app/app.py) (scelta del grafo e verifica di un insieme), [README.md](progetto/README.md), `requirements.txt`, cartelle `results/`, `figure/`, `data/`.
- **Ambiente:** `progetto/.venv` (Python 3.14, fuori dal repository grazie al `.gitignore`) con networkx, numpy, scipy, pandas, matplotlib, pytest, streamlit, ipykernel; versioni fissate in [progetto/requirements.txt](progetto/requirements.txt).
- Gantt: task "Cartella del codice e ambiente Python" (100%) nella giornata del 10/12; "Struttura del codice e generatori di grafi" al 70%.

---

## 2026-12-24

### 13. Punto 1: il gioco strategico
- **Richiesta:** fare il pull, capire a che punto siamo e portarsi avanti in serata, commentando tutto quello che si fa; alla fine fare il push.
- **Situazione al pull:** fatto tutto il lavoro di preparazione del 10/12; dal codice mancavano i punti 1-3. Sul Gantt eravamo indietro di circa due settimane (il punto 1 doveva chiudersi il 22/12). La data dell'appello nel Gantt è ancora un segnaposto: **da fissare con la data vera di consegna**, poi si ripianifica.
- **Ambiente su questo PC:** `progetto/.venv` ricreato con **Python 3.13** (qui non c'è il 3.14); le versioni di `requirements.txt` si installano senza modifiche; i 19 test esistenti passano.
- **Il gioco** ([src/strategico.py](progetto/src/strategico.py)):
  - azioni: 1 = entro nel security set, 0 = resto fuori;
  - payoff con `0 < c < alfa` (default 0.5 e 1): chi entra paga `c`; chi resta fuori paga `alfa` per ogni vicino rimasto fuori (ogni arco che lascia scoperto);
  - best response unica: **entro se almeno un vicino è fuori, esco se sono tutti dentro**;
  - **PNE = minimal network security set**. (⇒) In un PNE chi è fuori ha tutti i vicini dentro, quindi ogni arco è coperto; chi è dentro ha un vicino fuori, quindi non è superfluo. (⇐) In un minimal set chi è fuori ha tutti i vicini dentro (best response 0) e chi è dentro non è superfluo, quindi ha un vicino fuori (best response 1);
  - **exact potential game**: `Phi(s) = -c·|S| - alfa·#archi scoperti`. Un PNE esiste sempre (il massimo di Phi) e la BRD termina, perché ogni mossa alza Phi di almeno `min(c, alfa-c)`;
  - con `c >= alfa` la proprietà si rompe: le funzioni rifiutano questi parametri.
- **I tre algoritmi** (tutti restituiscono un `Risultato` con profilo finale, storia degli insiemi, iterazioni e flag `convergenza`):
  - **Best Response Dynamics**: asincrona, ordine dei nodi rimescolato a ogni giro, partenza da tutti fuori come nella figura della traccia. Un'iterazione è un giro completo. Si ferma al primo giro senza cambiamenti (= PNE);
  - **Fictitious Play con inerzia**: ogni nodo risponde alla frequenza con cui i vicini hanno giocato 1 e, con probabilità 0.5, ripete l'azione precedente. **Scelta motivata da una prova:** la versione classica simultanea oscilla (tutti entrano ed escono insieme, 10 convergenze su 70); con l'inerzia (Marden, Arslan e Shamma 2009) le convergenze sono 90 su 90;
  - **Regret Matching** di Hart e Mas-Colell (2000): si cambia azione con probabilità `rimpianto+ / (mu·t)`, con `mu = 2(alfa·grado_max + c)`.
  - **Criteri d'arresto esatti** (non "fermo da N turni"): FP si ferma quando il profilo è un PNE e ogni nodo lo sceglierebbe comunque in base alle credenze; RM quando il profilo è un PNE e nessuno ha rimpianto positivo. In entrambi i casi da lì non si esce più (dimostrazione nelle docstring).
- **Test** ([tests/test_strategico.py](progetto/tests/test_strategico.py)): PNE = minimal set per forza bruta su 9 grafi piccoli (cammino, ciclo, stella, completo, Petersen, grafo senza archi, ER, BA, regolare) e per diverse coppie `(c, alfa)`; potenziale esatto; i tre algoritmi convergono a un minimal set su 11 grafi × 5 seed; ripetibilità con il seed; partenza da un equilibrio (0 iterazioni) e da tutti dentro; dopo ogni giro della BRD c'è già un security set. Nuovo test anche per la sezione dell'app. **Totale: 83 test, tutti verdi.**
- **Esperimenti** ([esperimenti.py](progetto/esperimenti.py), 20 seed per ogni coppia grafo/algoritmo, grafi da circa 100 nodi con grado medio simile):

  | Grafo | BRD iter. / \|S\| | FP iter. / \|S\| | RM iter. / \|S\| |
  |---|---|---|---|
  | Traccia (20 nodi) | 1.9 / 12.9 | 16.0 / 12.8 | 103 / 12.8 |
  | Regolare d=3 | 2.0 / 63.0 | 23.1 / 61.9 | 241 / 62.3 |
  | Erdős-Rényi p=0.04 | 2.0 / 59.0 | 29.7 / 55.4 | 591 / 56.2 |
  | Barabási-Albert m=2 | 2.0 / 50.5 | 23.9 / 44.8 | 719 / 45.5 |

  - convergenza in 240 esecuzioni su 240, sempre a un minimal set;
  - **osservazione per il report:** la BRD è la più veloce (2 giri) ma trova insiemi più grandi. FP e RM esplorano di più (prima riempiono, poi sfoltiscono) e arrivano a insiemi più piccoli, soprattutto su Barabási-Albert (−11%), dove conviene sorvegliare gli hub e lasciare fuori le foglie;
  - con 20 seed ogni algoritmo trova quasi sempre 20 insiemi diversi: gli equilibri sono tanti;
  - output: [results/strategico_confronto.md](progetto/results/strategico_confronto.md) (+ CSV), [figure/brd_traccia.png](progetto/figure/brd_traccia.png) (stile della figura del docente: 15 → 13 nodi in 2 iterazioni), [figure/strategico_convergenza.png](progetto/figure/strategico_convergenza.png), [figure/strategico_soluzioni_traccia.png](progetto/figure/strategico_soluzioni_traccia.png).
- **Interfaccia** ([app/app.py](progetto/app/app.py)): sezione del punto 1 con scelta dell'algoritmo, del seed e della partenza (tutti fuori, tutti dentro, insieme scelto), e uno slider per scorrere le iterazioni.
- **Gantt:** fase 2 al 95% (manca solo la discussione nel report); task "Studio del problema" al 100%; interfaccia al 25%. Date non spostate in attesa della data di consegna.
- **Prossimi passi:** fissare la data di consegna e ripianificare; punto 2 (characteristic function, Shapley esatto e Monte Carlo, dallo Shapley a un minimal set, confronto con il punto 1).

---

## 2026-12-25

### 14. Tabella dello stato dei compiti
- **Richiesta:** a ogni fine lavoro, una tabella con cosa è fatto e cosa manca rispetto a tutto il progetto, come per i progetti NAI (`Desktop\Neuro\STATO_COMPITI.md`).
- **Fatto:** [STATO_COMPITI.md](STATO_COMPITI.md), una riga per ogni consegna della traccia (S = punto 1, C = punto 2, M = punto 3, R = osservazioni, X = fuori traccia), con le colonne *Cosa abbiamo fatto · Dove · Fatto* (✅ 🟡 ⬜). È importata da un nuovo [CLAUDE.md](CLAUDE.md), che contiene la regola: a fine lavoro si aggiorna la tabella, si mostra all'utente, poi commit e push.

### 15. Solo l'obbligatorio
- **Domanda dell'utente:** nella tabella ci sono punti facoltativi? È costruita solo sulla traccia, senza aggiunte che complicano il progetto?
- **Verifica riga per riga** sulla traduzione evidenziata:
  - "trovare un PNE" è l'unico obbligo del punto 1 sugli algoritmi. "Valutate di confrontare" i tre algoritmi è un suggerimento. Ora la riga S4 è segnata così; la vecchia riga "i tre algoritmi convergono" è diventata una nota di S3. È comunque già fatto;
  - "va bene se alcuni agenti restano unmatched" è un permesso, non una consegna: da riga M6 a nota;
  - reti reali SNAP: la traccia dice "potete", quindi è **facoltativo** e va **tolto** dalla tabella e dal Gantt (fase 5 accorciata da 5 a 3 giorni). `leggi_edgelist` resta nel codice, che non costa nulla;
  - tolte anche le aggiunte mie che non servono alla traccia: notebook `demo.ipynb`, animazioni GIF e cartella `data/` dalla proposta di zip (step 7), e l'idea del vertex cover *minimo* dai prossimi passi dello step 13;
  - resta il Fictitious Play con inerzia: senza inerzia non converge, quindi serve per S3.
- **Decisioni dell'utente:** Streamlit **resta** come unico extra, da fare solo a fine progetto se c'è tempo; slide in **inglese e italiano**.
- **Struttura dello zip aggiornata** (sostituisce lo step 7): `Report.pdf`, `Slides.pdf`, `README.md`, `requirements.txt`, `src/`, `esperimenti.py`, `tests/`, `results/`, `figure/`, `app/` (extra).

### 16. Slide beamer (inglese e italiano)
- **Richiesta:** preparare le slide beamer Madrid come nei due progetti NAI.
- **Fatto:** cartella [documentazione/slide/](documentazione/slide/), stessa struttura di `Project2_CCN+`:
  - `stile_comune.tex` + `tema_slide.tex`: tema Madrid con i colori di default, 16:9; riquadri come blocchi beamer (blu = definizione o pannello, verde = esempio, rosso = attenzione o "To do"). La lingua di babel e i titoli dei riquadri si scelgono nella singola versione;
  - [Slide_AGT.tex](documentazione/slide/Slide_AGT.tex) (inglese) e [Slide_AGT_IT.tex](documentazione/slide/Slide_AGT_IT.tex) (italiano, traduzione fedele): stesse **14 slide**, sulla scaletta delle Osservazioni della traccia (problema, modellazione, soluzioni con esperimenti, estensioni);
  - `compila.sh` le compila insieme in `documentazione/pdf/[CONSEGNA] Slide_AGT.pdf` e `[CONSEGNA] Slide_AGT_IT.pdf`; entrambe con 0 overfull, pagine controllate a vista.
- **Contenuto:** titolo, indice, *1. Network security set* (definizioni, minimale ≠ minimo, figura della traccia); punto 1 completo: il gioco, il teorema PNE = minimal NSS con la dimostrazione e il potenziale, i tre algoritmi, la BRD sul grafo della traccia, la tabella del confronto. Punti 2 e 3 e conclusioni hanno un riquadro "To do" con quello che andrà inserito, da togliere prima della consegna.
- **Figure in inglese:** titoli ed etichette dei grafici di `esperimenti.py` tradotti in inglese, perché le stesse figure vanno in entrambe le versioni, come in NAI. I risultati rigenerati sono identici.
- **Regola (in CLAUDE.md):** ogni modifica alle slide si fa in entrambe le versioni nello stesso momento, poi si compila e si controlla.

### 17. Punto 2: il gioco coalizionale
- **Richiesta:** fare il punto 2 e, a ogni punto finito, fare il push.
- **Il gioco** ([src/coalizionale.py](progetto/src/coalizionale.py)): giocatori = nodi, coalizione = insieme di nodi. **Tre characteristic function**, tutte massime esattamente sui security set (verificato su ogni coalizione di 6 grafi):
  - `v_copertura(C)` = 1 se C è un NSS, altrimenti 0 (simple game). Lo Shapley value è la probabilità di essere il nodo che completa la copertura. Non ha una formula chiusa;
  - `v_archi(C)` = numero di archi coperti; |E| − v è "quanto manca" (archi scoperti);
  - `v_protetti(C)` = numero di nodi protetti secondo la definizione della traccia (in C, oppure con tutti i vicini in C).
- **Additività** (il suggerimento della traccia), usata per ottenere **formule chiuse esatte su qualsiasi grafo**:
  - `v_archi` = somma dei giochi dei singoli archi; nel gioco di un arco ognuno dei due estremi riceve 1/2 ⇒ **φᵢ = dᵢ/2**;
  - `v_protetti` = somma dei giochi dei singoli nodi j; nel gioco di j, j è pivotale con probabilità d/(d+1) e ogni vicino con 1/(d(d+1)) ⇒ **φᵢ = dᵢ/(dᵢ+1) + Σ_{j∈N(i)} 1/(dⱼ(dⱼ+1))**;
  - `somma(funzioni, pesi)` costruisce combinazioni lineari; il test controlla che lo Shapley della somma sia la somma degli Shapley.
- **Calcolo dello Shapley value:**
  - esatto con la formula sui sottoinsiemi: v calcolata una volta su tutte le 2^n coalizioni, in blocco con numpy (maschere di bit). Il grafo della traccia (2^20 ≈ 10^6 coalizioni) richiede circa 1 s; limite a 22 nodi;
  - Monte Carlo: media dei contributi marginali su ordini casuali, O(n+m) per campione grazie ai contributi marginali incrementali di ogni funzione;
  - per una characteristic function qualsiasi, definita solo con `valore`, ci sono ripieghi generici (più lenti), quindi il codice funziona con qualunque funzione.
- **Dallo Shapley value a un minimal NSS** (`minimal_set_da_shapley`): si aggiungono i nodi per φ decrescente (solo se coprono un arco nuovo) finché tutto è coperto, poi si tolgono i superflui per φ crescente. Basta una passata. Il risultato è **sempre minimale, quindi anche un PNE del punto 1**: l'approccio coalizionale *sceglie* uno degli equilibri.
- **Test** ([tests/test_coalizionale.py](progetto/tests/test_coalizionale.py), 121 nuovi):
  - i tre modi di calcolare v coincidono (definizione, contributi marginali, maschere);
  - Shapley esatto = definizione su tutte le permutazioni;
  - formule chiuse = esatto, anche sul grafo della traccia;
  - efficienza, additività, ripieghi generici;
  - Monte Carlo entro 4σ (σ dalla disuguaglianza di Popoviciu) e con errore che scende all'aumentare dei campioni;
  - minimal set e PNE su 8 grafi e anche con φ casuali.
  - Due test erano sbagliati da parte mia: una tolleranza relativa troppo stretta per valori piccoli, e l'affermazione falsa che la stima Monte Carlo di un gioco *simmetrico* sia esatta (lo è per un gioco *additivo*). Li ho corretti. **Totale: 204 test, tutti verdi.**
- **Risultati** (`python esperimenti.py`, circa 40 s):
  - **Grafo della traccia**: è 3-regolare, quindi **le due formule chiuse sono costanti** (φ = 1.5 e φ = 1 per tutti: su un grafo d-regolare valgono d/2 e d/(d+1) + d·1/(d(d+1)) = 1). Anche `v_copertura` esatto varia pochissimo (da 0.0487 a 0.0511): i più importanti sono i nodi dei **triangoli** 7-14-2, 0-12-19 e 13-10-15, perché un NSS deve contenere almeno due vertici di ogni triangolo. Con differenze così piccole nemmeno 10^4 campioni Monte Carlo bastano a ordinarli (errore 0.0018). Tutte e tre le funzioni danno un minimal set di 13 nodi ([figure/coalizionale_traccia.png](progetto/figure/coalizionale_traccia.png));
  - **Monte Carlo**: errore ∝ 1/√N per tutte e tre ([figure/coalizionale_monte_carlo.png](progetto/figure/coalizionale_monte_carlo.png));
  - **Confronto con il punto 1** (|S| medio, 20 seed dove c'è casualità; [results/coalizionale_confronto.md](progetto/results/coalizionale_confronto.md)):

    | Grafo | Shapley formule | Shapley v_copertura (MC 1000) | Ordine casuale | BRD | FP | RM |
    |---|---|---|---|---|---|---|
    | Traccia | 13.0 | 13.2 | 12.8 | 12.9 | 12.8 | 12.8 |
    | Regolare d=3 | 62.0 | 62.4 | 63.6 | 63.0 | 61.9 | 62.3 |
    | Erdős-Rényi | 55.0 | 54.7 | 59.5 | 59.0 | 55.4 | 56.2 |
    | Barabási-Albert | 45.0 | 44.5 | 50.5 | 50.5 | 44.8 | 45.5 |

  - **Osservazioni per il report:** su ER e BA lo Shapley value aiuta davvero, perché dà insiemi come il miglior algoritmo strategico (FP) e molto più piccoli dell'ordine casuale. La BRD partendo da tutti fuori si comporta proprio come l'ordine casuale (50.5 contro 50.5 su BA). Sui grafi regolari lo Shapley value non porta informazione. Le formule chiuse sono deterministiche e locali (servono solo i gradi): 0.3 ms contro i circa 130 ms di Monte Carlo. `v_archi` e `v_protetti` scelgono lo stesso insieme su 3 grafi su 4 (Jaccard 0.96 su ER). Strategico = decentralizzato e con tanti equilibri diversi; coalizionale = una sola classifica centrale.
- **Slide** (inglese e italiano insieme): le 3 slide del punto 2 sono complete (le tre funzioni con le formule per additività, procedura e Monte Carlo con l'avvertenza sui grafi regolari, confronto con la figura). Corretto un mio refuso: il minimal set è un PNE del "punto 1", non del "punto 2". Entrambi i deck hanno 0 overfull.
- **Gantt:** fase 3 al 95% (manca solo la discussione nel report).

### 18. Punto 3: assegnazione ai vendor
- **Richiesta:** fare il punto 3 e fare il push alla fine.
- **Modello** ([src/matching.py](progetto/src/matching.py)):
  - giocatori = il minimal set trovato dalla **BRD** (punto 1, seed 0), come chiede la traccia ("ora che avete trovato almeno un minimal NSS");
  - dati casuali come nella traccia, con seed: budget interi in [1, 100]; per ogni vendor prezzo in [1, 100] e security level in [1, 10]. La traccia non dice quanti vendor ci sono né quanti articoli hanno: negli esperimenti **5 vendor**; capacità casuali in [1, ⌈|S|/5⌉] oppure uguali per tutti;
  - **utility** di una coppia compatibile: `u = λ·livello/10 + (1−λ)·(1 − prezzo/budget)`, λ = 0.5. Sicurezza e risparmio stanno entrambi in [0, 1]; lo stesso prezzo pesa di più su un budget piccolo. Prezzo > budget = incompatibile. Unmatched = 0. Ogni coppia compatibile ha u > 0, quindi essere abbinati conviene sempre.
- **Caso 1, articoli infiniti:** il welfare è una somma di termini indipendenti, quindi l'ottimo dà a ognuno il vendor compatibile migliore. Unmatched solo per budget (budget < prezzo minimo).
- **Caso 2, articoli limitati:** b-matching bipartito di peso massimo, ridotto a un **problema di assegnamento**: ogni vendor diventa c_k caselle, più una casella "unmatched" a utility 0 per ogni giocatore; le coppie incompatibili sono vietate. Risolto in modo esatto con `scipy.optimize.linear_sum_assignment` (algoritmo ungherese). Ora un giocatore può restare fuori anche per capacità (`motivi_unmatched` distingue "budget" e "capacità").
- **Riferimento:** `assegna_greedy`, in cui i giocatori scelgono uno alla volta in ordine casuale il vendor migliore ancora disponibile. Serve a misurare quanto rende il planner.
- **Test** ([tests/test_matching.py](progetto/tests/test_matching.py), 46 nuovi):
  - intervalli dei dati; utility (incompatibilità, intervallo (0, 1], monotonia, peso λ);
  - **ottimalità di entrambi i casi contro la forza bruta** su 8 istanze piccole; ammissibilità su istanze grandi;
  - relazioni: limitato ≤ infinito, greedy ≤ ottimo, capacità abbondante = caso 1, greedy = ottimo senza capacità; motivi degli unmatched; casi limite.
  - Un test era fragile per colpa mia: richiedeva che con 200 estrazioni uscissero gli estremi 1 e 100. Ora usa 2000 estrazioni. **Totale: 250 test, tutti verdi.**
- **Risultati** (`python esperimenti.py`, circa 1 minuto):
  - **traccia** ([figure/matching_traccia.png](progetto/figure/matching_traccia.png)), 13 giocatori, 5 vendor: con articoli infiniti 12 su 13 scelgono lo stesso vendor (prezzo 18, livello 10), welfare 9.83, 1 unmatched per budget (budget 6). Con 2 articoli per vendor: welfare 4.87, 4 unmatched;
  - **medie su 20 istanze per classe di grafo** ([results/matching_confronto.md](progetto/results/matching_confronto.md)): il greedy ottiene l'88-91% del welfare ottimo; gli esclusi per capacità hanno **budget medio 28-36** contro 71-76 degli abbinati;
  - **welfare e scarsità** ([figure/matching_capacita.png](progetto/figure/matching_capacita.png)): con articoli totali pari al 10% dei giocatori il welfare è il 19% del caso 1; con il 100% il 70%; anche con il 150% resta all'**81%**, perché con articoli infiniti quasi tutti vogliono lo stesso vendor economico e sicuro, e quando finisce chi ha poco budget non può permettersi gli altri. Circa il 16% resta fuori per budget, qualunque sia la capacità.
  - **Osservazioni per il report:** massimizzare la somma delle utility con questa utility **favorisce chi ha più budget** (tema di equità → estensioni: massimo del minimo, Nash welfare). Il grafo conta solo attraverso il numero di giocatori |S|: la struttura del grafo non entra nel matching.
- **Slide** (inglese e italiano insieme): le 2 slide del punto 3 e le **conclusioni con le estensioni** sono complete (costi diversi per nodo, equità, stable matching con preferenze dei vendor, vendor strategici e aste/VCG, reti reali). Ora il deck non ha più riquadri "To do"; 0 overfull in entrambe le versioni.

### 19. Data di consegna e nuovo piano
- **Comunicato dall'utente:** la consegna è il **3 gennaio 2027**.
- **Gantt rifatto** ([pianificazione.gan](pianificazione.gan)): i task completati sono stati spostati alle date reali (10/12, 24/12, 25/12), senza più dipendenze. Piano dei giorni rimasti (tutti lavorativi, weekend compresi):
  - 26-28/12 stesura del report, 29/12 revisione;
  - 30/12 revisione delle slide, 31/12 prova cronometrata (e Streamlit, extra, solo se c'è tempo);
  - 1/1 zip e verifica da zero, 2/1 margine;
  - 3/1 **consegna** (milestone).
- Date sulle slide: "3 January 2027" / "3 gennaio 2027". Scadenza scritta anche in CLAUDE.md e in STATO_COMPITI.md.
- **Ancora da decidere:** la lingua del report.

---

## 2026-12-26

### 20. Report (inglese e italiano)
- **Richiesta:** scrivere il report e considerarlo come lavoro del 26/12. In realtà è stato scritto la sera del 25/12 ed è registrato qui al 26/12, come richiesto dall'utente. Prima, una spiegazione di Streamlit: una libreria Python che trasforma uno script in una pagina web interattiva locale (`streamlit run app.py`). Per noi serve solo come demo dei tre punti con slider e grafi colorati; resta l'unico extra, da fare solo se avanza tempo.
- **Lingua:** era ancora da decidere. Ho scritto il report **in inglese e in italiano** con lo stesso contenuto, come le slide; **la scelta è da confermare con l'utente**, che deciderà quale versione mettere nello zip.
- **Fatto:** cartella [documentazione/report/](documentazione/report/), con la stessa organizzazione delle slide:
  - [stile_report.tex](documentazione/report/stile_report.tex): preambolo comune (article A4 11pt come il report NAI `Report_BBH.tex`, macro `\NSS`, `\PNE`, `\BRD` come nelle slide; figure prese da `progetto/figure/`);
  - [Report_AGT.tex](documentazione/report/Report_AGT.tex) (inglese) e [Report_AGT_IT.tex](documentazione/report/Report_AGT_IT.tex) (italiano): **9 pagine** ciascuno, 0 overfull, pagine controllate a vista;
  - `compila.sh` compila entrambe in `documentazione/pdf/[CONSEGNA] Report_AGT.pdf` e `[CONSEGNA] Report_AGT_IT.pdf`.
- **Contenuto** (la traccia chiede "scelte di design e di modellazione e la soluzione implementata"):
  1. *Problema*: NSS = vertex cover, lemma del nodo superfluo (con dimostrazione), minimale ≠ minimo, struttura del codice e grafi usati;
  2. *Punto 1*: gioco e payoff, **perché servono entrambe le disuguaglianze 0 < c < α** (controesempi per c ≥ α e c = 0), teorema PNE ⇔ minimal NSS con dimostrazione, potenziale esatto con il limite sul numero di mosse della BRD ((cn + α|E|)/min(c, α−c), cioè n + 2|E| con i default), i tre algoritmi (perché il FP con inerzia), criteri d'arresto esatti, tabella e due figure, discussione (perché FP e RM trovano insiemi più piccoli: prima riempiono, poi sfoltiscono e tengono gli hub);
  3. *Punto 2*: le tre characteristic function, derivazione delle formule chiuse per additività, calcolo esatto e Monte Carlo (limite di Popoviciu), procedura Shapley → minimal set con la dimostrazione che basta una potatura, risultati sulla traccia (triangoli), tabella di confronto con il punto 1 e discussione;
  4. *Punto 3*: modello, motivazione di ogni scelta della utility, caso 1 e riduzione del caso 2 all'assegnamento, greedy di riferimento, risultati (traccia, medie, scarsità) e discussione su efficienza ed equità;
  5. *Riproducibilità* (requirements, `esperimenti.py`, 250 test); 6. *Conclusioni ed estensioni*; bibliografia (Monderer-Shapley, Hart-Mas-Colell, Marden-Arslan-Shamma, Shapley, Castro et al., Kuhn, NetworkX).
- **Verifiche:** i 250 test passano (17 s); ogni numero del report è stato preso da `progetto/results/`. Due correzioni mie durante la rilettura: v(∅) = 0 non vale per `v_protetti` se il grafo ha nodi isolati (tolta l'affermazione); il limite di Popoviciu riguarda l'intervallo dei contributi marginali, non quello di v.
- **Da notare per la revisione:** nella figura `coalizionale_traccia.png` i titoli usano ancora i nomi italiani del codice (`v_copertura`, …); nel report sono spiegati tra parentesi accanto ai nomi inglesi `v_cov`, `v_edges`, `v_prot`.
- **Gantt:** "Stesura del report" al 100% il 26/12, fase 6 al 75% (manca la revisione del 29/12); le discussioni dei confronti dei punti 1 e 2 risultano scritte. I giorni 27-28/12 restano di margine.

### 21. Interfaccia Streamlit completa (extra)
- **Richiesta (25/12, sera):** completare subito l'interfaccia, prima delle revisioni, per vedere dal vivo cosa abbiamo realizzato.
- **Fatto** in [progetto/app/app.py](progetto/app/app.py), senza logica nell'interfaccia (chiama solo `src/`). Il grafo si sceglie a sinistra, poi quattro schede:
  - *Verifica di un insieme*: c'era già;
  - *Punto 1*: c'era già; aggiunto lo slider del costo c (α fissato a 1, perché conta solo il rapporto);
  - *Punto 2*: characteristic function, metodo di calcolo (formula chiusa, esatto fino a 20 nodi, Monte Carlo), nodi colorati per Shapley value e minimal set con il bordo rosso;
  - *Punto 3*: giocatori dal punto 1 o dal punto 2, numero di vendor, λ, articoli infiniti o limitati; welfare ottimo e greedy, nodi colorati per vendor, tabelle con i motivi degli unmatched.
- **Corretto:** un grafo regolare con grado ≥ numero di nodi faceva andare in errore l'app; ora mostra un messaggio.
- **Verifiche:** 3 test nuovi, **253 in totale, tutti verdi**. Con i valori iniziali il punto 3 dà gli stessi numeri del report (9.83 e 4.87). Schede controllate a vista in Chrome.
- Aggiornato a 253 il numero di test nel report (inglese e italiano, ricompilati), nel README e nella tabella; Gantt: fase 5b al 100%.

### 22. Guida nella barra laterale dell'app
- **Richiesta (25/12, sera):** una sezione che spieghi in pratica come funziona il progetto.
- **Fatto:** sezione "Guida" sotto la scelta del grafo, con sei voci che si aprono: il problema in breve, da dove comincio, punto 1, punto 2, punto 3, come leggere i colori. I testi stanno nel dizionario `GUIDA` di [progetto/app/app.py](progetto/app/app.py).
- **Verifiche:** 1 test nuovo (la guida resta visibile anche con un grafo non valido), **254 in totale, tutti verdi**; pagina controllata a vista. Numero di test aggiornato in report (ricompilati), README e tabella.
- **Corretto su richiesta dell'utente:** la guida non sta più nella barra laterale; è la prima scheda ("Guida") del pannello centrale, con il testo per esteso. Test adattato; ancora 254, tutti verdi.

### 23. Cartella di consegna
- **Richiesta (25/12, sera):** quante pagine può avere al massimo il documento, e una cartella con tutto ciò che va consegnato, da cui creare lo zip.
- **Limite di pagine:** la traccia non ne fissa nessuno per il report; l'unico limite è la presentazione di 10 minuti. Non indica neanche un formato per lo zip. Il report è di 9 pagine, le slide sono 14.
- **Fatto:** [prepara_consegna.sh](prepara_consegna.sh) crea `consegna/Alfredo_Faro_AGT_Project/` (44 file, 6.3 MB): report e slide in inglese (`Report.pdf`, `Slides.pdf`) e in italiano (`_IT`), README, requirements, `src/`, `esperimenti.py`, `tests/`, `results/`, `figure/`, `app/`. La cartella è fuori dal repository perché si rigenera: **va rilanciato lo script dopo ogni modifica** a report, slide o codice.
- **Pulizia per la consegna:** tolti dal README i rimandi a file che nello zip non ci sono e la colonna "Stato"; tolti `ipykernel` dai requirements (il notebook non c'è) e il riferimento al Gantt in `esperimenti.py`.
- **Collaudo da zero** su una copia: ambiente nuovo dai requirements, 254 test verdi, `esperimenti.py` rigenera gli stessi risultati (cambiano solo i tempi di esecuzione).

### 24. Abstract su una pagina a parte
- **Richiesta (25/12, sera):** nel report l'abstract deve stare da solo; il resto comincia su una pagina nuova.
- **Fatto** in entrambe le versioni: titolo e abstract sulla prima pagina, la sezione 1 parte dalla seconda. Il report passa da 9 a **10 pagine**, 0 overfull, pagine controllate a vista. Cartella di consegna rigenerata.

### 25. Copertina e indice del report
- **Richiesta (25/12, sera):** aggiungere l'indice e una copertina curata.
- **Fatto** in entrambe le versioni: copertina con le fasce nel blu delle slide e il grafo della traccia disegnato in TikZ (minimal set in rosso, dati di `src/grafi.py`); poi l'abstract da solo, l'indice su una pagina e la sezione 1 su una pagina nuova. La copertina è il comando `\copertina` di [stile_report.tex](documentazione/report/stile_report.tex), con i testi nelle due lingue.
- `compila.sh` del report fa ora tre passate invece di due, perché l'indice si assesti. Il report è di **12 pagine** (copertina compresa), 0 overfull, pagine controllate a vista. Cartella di consegna rigenerata.
- **Corretto su richiesta dell'utente:** niente fascia in fondo alla copertina. Titolo, nome, corso e data stanno tutti nella fascia blu in alto; sotto c'è solo il grafo con la didascalia.

### 26. Video di ripasso, prima scena (extra)
- **Richiesta (26/12):** un video animato che affianchi la traccia alla costruzione degli oggetti, per verificare a vista quello che è stato fatto. È personale: non va all'esame né nello zip.
- **Scelta:** Manim invece dei generatori video con l'AI (Higgsfield e simili), che inventerebbero nodi, archi e numeri. Manim è installato in `D:/Manim/venv`, separato da `progetto/.venv`.
- **Fatto:** [video/s3_brd.py](video/s3_brd.py), consegna S3 sul grafo della traccia (seed 0, come `figure/brd_traccia.png`), in tre parti: la BRD turno per turno, la prova che nessuno dei 20 nodi vuole cambiare, la prova che nessuno dei 13 nodi del set si può togliere. Le mosse si registrano mentre gira la vera `best_response_dynamics`; degli `assert` fermano il rendering se un'affermazione del video è falsa.
- **Da ricordare:** il set trovato ha 13 nodi, quello della figura della traccia 12. Sono entrambi minimali: minimale non vuol dire minimo.
- **Per rigenerarlo:** `D:/Manim/venv/Scripts/python video/genera.py S3_BRD` (con `-b` una bozza veloce).

### 27. Video di ripasso, episodio 0 a racconto
- **Richiesta (26/12):** il video S3 dà troppe cose per scontate; meglio una storiella.
- **Fatto:** [video/s0_storia.py](video/s0_storia.py), con la metafora di `traccia-metafora.tex`. Una cittadina di 6 posti e 7 strade buie: prima il problema (tutto illuminato, nessuna guardia di troppo), poi il gioco (mezza moneta per la guardia, una di multa per ogni strada buia, cioè c = 0.5 e α = 1), infine la traduzione nei termini dell'esame e la stessa partita sul grafo della traccia.
- La partita è la vera `best_response_dynamics` con seed 6, scelta perché la prima guardia diventa superflua: restano 3 guardie, contro le 4 del set minimale costruito a mano nella prima parte (minimale non vuol dire minimo).
- `genera.py` prende ora il nome dell'episodio: `video/genera.py S0_Storia` oppure `S3_BRD`.

### 28. Video di ripasso, puntate sui tre algoritmi e sui punti 2 e 3
- **Richiesta (26/12):** il primo video a racconto è piaciuto; fare tutti quelli che restano.
- **Fatto**, nella stessa cittadina e con le parole dell'esame solo alla fine:
  - [video/s4_tremodi.py](video/s4_tremodi.py): BRD (guardo adesso), Fictitious Play (il quaderno; senza inerzia la città oscilla, con la moneta si ferma, seed 92), Regret Matching (il rimpianto, seed 289, una partita più corta del solito) e confronto da `strategico_confronto.csv`;
  - [video/c_merito.py](video/c_merito.py): tre giudici (characteristic function), Shapley value come media sui 720 ordini, additività, Monte Carlo, dalla classifica al minimal set, limite sui grafi regolari;
  - [video/m_negozi.py](video/m_negozi.py): budget, utility, articoli infiniti e limitati (istanza con seed 101), greedy contro ottimo, chi resta fuori, riassunto del progetto.
- Pezzi comuni in [video/racconto.py](video/racconto.py). I file in `D:/Manim/video/` sono numerati nell'ordine di visione.

### 29. Video di ripasso: introduzioni e conclusioni
- **Richiesta (27/12):** ogni video deve avere una parte iniziale e una finale (introduzione, che cosa si è appreso) collegate agli altri, perché i video sono uno stack da guardare in sequenza.
- **Fatto** in [video/cornici.py](video/cornici.py): uno stack di cinque piani che si costruisce dal basso. L'introduzione dice a che punto siamo e che cosa si capirà; la conclusione riassume e lascia la domanda a cui risponde il video successivo. Quella del video 2 spiega i simboli e il potenziale Φ, che prima erano dati per noti.
- **Corretto nei contenuti:** nel video 3 si vede il rimpianto calare fino a zero; nel video 4 è spiegato da dove vengono i meriti del terzo giudice, ed è detto che il confronto 4 contro 3 guardie dipende anche dall'ordine dell'elenco a pari merito.
- `genera.py`: scene da più sorgenti e al massimo 3 rendering insieme. Rendere più scene nello stesso processo di Manim può andare in crash: si usa un processo per scena.
- **Crash casuale di Manim:** durante il rendering finale la scena Storia3 si è interrotta senza errori nel log; rilanciata da sola (`genera.py S0_Storia Storia3`) è riuscita. Se `genera.py` scrive «Scene fallite», il video resta quello vecchio: basta rilanciare quella scena.

### 30. Video di ripasso: a quale richiesta della traccia rispondono
- **Domanda dell'utente (27/12):** all'inizio dei video è spiegato a quale parte della traccia si risponde? Solo in parte: c'era il punto (1, 2, 3), non la richiesta precisa; solo il video 2 mostrava la frase della traccia.
- **Aggiunto in tutti i video:** nell'introduzione la frase della traccia con sotto la stessa cosa detta con la città; durante il video un'etichetta in alto con la richiesta in corso (nel video 2 c'era già la barra in basso); nella conclusione le richieste con la spunta e che cosa abbiamo fatto.
- Le frasi sono in [video/consegne.py](video/consegne.py), con le sigle di `STATO_COMPITI.md`. All'avvio ogni citazione viene cercata in `documentazione/traccia-progetto.tex`: se non c'è, il rendering si ferma.
- `genera.py`: se una scena va in crash (non per un errore Python) la riprova una volta da sola.

### 31. Tabella video, traccia e codice
- **Richiesta (27/12):** [VIDEO_E_TRACCIA.md](VIDEO_E_TRACCIA.md) dice, per ogni video, a quale richiesta della traccia siamo, che cosa risolviamo e con quali funzioni del codice. I link portano alla riga della funzione: se il codice cambia, le righe vanno ricontrollate.

### 32. Commenti sopra le funzioni di grafi.py
- **Richiesta (27/12):** sopra ogni funzione o oggetto di [grafi.py](progetto/src/grafi.py) c'è un commento semplice che dice che cosa fa. Il codice non cambia (254 test passati). Sopra i generatori c'è anche la definizione di ogni tipo di grafo (regolare, Erdős-Rényi, Barabási-Albert). Aggiornati i link e il conteggio delle righe in `VIDEO_E_TRACCIA.md`.

### 33. Slide di studio su grafi.py
- **Richiesta (27/12):** slide beamer, come quelle di consegna, che spiegano ogni funzione e oggetto di [grafi.py](progetto/src/grafi.py) con delle figure.
- **Fatto:** [documentazione/pdf/slide-grafi.pdf](documentazione/pdf/slide-grafi.pdf), 20 slide in italiano; sorgenti in [documentazione/studio/](documentazione/studio/), si compila con `sh compila.sh`. Per ogni pezzo: l'idea, il codice, una prova e una figura.
- **Aggiunto su richiesta (27/12):** in fondo alla slide di ogni pezzo il riquadro «Perché è necessaria», con il motivo preso da dove il codice la usa davvero (`leggi_edgelist` non lo è: la usano solo i test).
- Sono solo per studiare: fuori dallo zip, le slide di consegna non cambiano.
- [figure_grafi.py](documentazione/studio/figure_grafi.py) disegna le figure con le vere funzioni e, prima di compilare, controlla che il codice mostrato sia in `grafi.py` e che i 18 esempi diano il risultato scritto. Se `grafi.py` cambia, la compilazione si ferma e segnala la riga.

### 34. Slide di studio su strategico.py
- **Richiesta (27/12):** le stesse slide anche per [strategico.py](progetto/src/strategico.py).
- **Fatto:** [documentazione/pdf/slide-strategico.pdf](documentazione/pdf/slide-strategico.pdf), 26 slide in italiano con figure, 48 esempi eseguiti davvero e riquadro «Perché è necessaria». La BRD si vede mossa per mossa, il Fictitious Play con e senza inerzia, il Regret Matching con il rimpianto che scende a zero.
- Nei riquadri è scritto che `payoff`, `potenziale` e `tutti_i_pne` non servono agli algoritmi: le usano solo i test, per verificare la teoria.
- Parti comuni alle due presentazioni in [stile_studio.tex](documentazione/studio/stile_studio.tex) e [comune.py](documentazione/studio/comune.py); `sh compila.sh` le compila tutte, `sh compila.sh strategico` solo una. Il testo delle slide su `grafi.py` è rimasto identico.

### 35. Slide su strategico.py riscritte riga per riga
- **Richiesta (28/12):** il PDF non era lineare; doveva spiegare il codice, oltre ai concetti, per poterlo imparare.
- **Fatto:** [slide-strategico.pdf](documentazione/pdf/slide-strategico.pdf) riscritto, 35 slide. Segue il file dall'alto in basso e mostra tutte le 170 righe di codice con il loro numero vero, ognuna con la spiegazione accanto o sotto. Ci sono poi i tre algoritmi in esecuzione con i valori delle variabili, il confronto dello scheletro, un esercizio da completare con le soluzioni e le domande «riga per riga».
- [figure_strategico.py](documentazione/studio/figure_strategico.py): ora controlla anche che nessuna riga di codice manchi o sia fuori ordine, e ricava le tabelle di esecuzione rifacendo gli algoritmi (stessa storia delle funzioni vere, altrimenti si ferma).

### 36. Guida per avviare il progetto dal Desktop
- **Richiesta (28/12):** una slide PDF su come far partire il progetto avendo la cartella di consegna sul Desktop.
- **Fatto:** [slide-avvio.pdf](documentazione/pdf/slide-avvio.pdf), 8 slide, solo per uso personale; sorgente [Slide_avvio.tex](documentazione/studio/Slide_avvio.tex) (istruzioni di compilazione in testa al file).
- Comandi provati su una copia temporanea della consegna, da zero, con Python 3.13.1: installazione in circa 5 minuti, 254 test passati, esperimenti e app funzionanti.
- **Da sistemare prima dello zip:** `consegna/` è ferma al 25/12 (va rilanciato `prepara_consegna.sh`); il README dice «Dalla cartella `progetto`», che nella consegna non esiste, e usa `activate`, che Windows può bloccare.

### 37. Slide su strategico.py: perché 0 < c < alfa
- **Richiesta (28/12):** spiegare bene la condizione nelle slide. Aggiunte due slide (10 e 11, ora sono 37): il conto che fa ogni nodo, e che cosa si rompe con c troppo alto o nullo. La figura mostra tre situazioni stabili, verificate con `payoff_azione`.

### 38. Il campo «convergito» diventa «convergenza»
- **Richiesta (28/12):** «convergito» non è italiano. Rinominato in `convergenza` in codice, test, app, README, slide di studio, sorgenti dei video e nell'intestazione di `strategico_esecuzioni.csv`. Il funzionamento non cambia.

### 39. Quali PDF del prof servono per il progetto
- **Richiesta (28/12):** tabella in fondo a [VIDEO_E_TRACCIA.md](VIDEO_E_TRACCIA.md) con le lezioni e i laboratori necessari (Lesson 3, 4, 5, 6, 8, Lab 03 e 08), le pagine e il punto del progetto in cui servono. Le pagine vengono da una ricerca dei concetti nel testo dei PDF.

### 40. Commenti sopra le funzioni di strategico.py
- **Richiesta (28/12):** usare nel codice la spiegazione in italiano semplice, perché le funzioni erano difficili da capire. Sopra ogni funzione di [strategico.py](progetto/src/strategico.py) c'è ora un commento: che cosa fa («È una funzione che...»), che cosa NON fa e un esempio. Il codice eseguito è identico.
- Le righe sono passate da 393 a 462: aggiornati i numeri di riga nelle slide di studio e i link in `VIDEO_E_TRACCIA.md`.

### 41. Slide sui tre algoritmi con tre nodi
- **Richiesta (28/12):** un PDF con esempi di nodi semplici per capire meglio i tre algoritmi e le differenze.
- **Fatto:** [slide-algoritmi.pdf](documentazione/pdf/slide-algoritmi.pdf), 16 slide. Rete A – B – C, con due soli equilibri ({B} e {A, C}). Con i seed scelti (BRD 5, FP 0, RM 200) i tre algoritmi vivono la stessa storia (entrano A e B, poi A esce), ognuno per un motivo diverso. Ci sono anche l'oscillazione del Fictitious Play su due nodi, 1000 partite a testa e un quiz con le risposte.
- Le tabelle vengono da partite vere: [figure_algoritmi.py](documentazione/studio/figure_algoritmi.py) controlla che la storia sia uguale a quella delle funzioni di `strategico.py`. Si compila con `sh compila.sh algoritmi`.
- **Aggiunto su richiesta (28/12):** nelle tabelle delle partite, sotto ogni giro o turno, la riga «Ci si ferma?» con la risposta e il perché, calcolata dalla partita (tutti e tre gli algoritmi; anche nella tabella della BRD di `slide-strategico.pdf`).
- **Corretto (28/12):** la moneta del Fictitious Play era indicata con «ferma/libera», ambiguo. Ora è testa (resto fermo) o croce (seguo il quaderno), come nel video 3.

### 42. Slide di consegna: perché l'inerzia nel Fictitious Play
- **Osservazione dell'utente (28/12):** l'inerzia è una nostra aggiunta, quindi nelle slide finali va spiegata. Prima c'era solo «inerzia 0.5», senza dire che cos'è.
- **Fatto** nella slide «Tre algoritmi iterativi», in inglese e in italiano: riquadro «Una nostra scelta» con problema, che cos'è (la moneta) ed effetto. Le slide restano 14. Nel report la scelta era già spiegata (§2.3).
- **Aggiunto su richiesta (28/12):** nella stessa slide il riferimento alla lezione del prof in cui si dice che il FP non garantisce la convergenza (Lesson 4, slide 78), nel riquadro e tra le fonti.

### 43. Slide di studio e commenti su coalizionale.py
- **Richiesta (29/12):** studiare [coalizionale.py](progetto/src/coalizionale.py) come fatto nei giorni scorsi per gli altri file.
- **Commenti:** sopra ogni funzione e ogni scheda c'è una spiegazione semplice («È una funzione che...», che cosa NON fa, un esempio sulla rete A – B – C). Il codice eseguito è identico (stesso albero sintattico, 254 test passati). Le righe passano da 379 a 447: aggiornati i link in `VIDEO_E_TRACCIA.md`.
- **Slide:** [slide-coalizionale.pdf](documentazione/pdf/slide-coalizionale.pdf), 41 slide, tutte le 187 righe di codice in ordine e 45 esempi eseguiti. Shapley value a mano su tre nodi (6 ordini, poi 4 gruppi con i pesi), maschere di bit da zero, i contributi lungo un ordine di arrivo, Monte Carlo campione per campione, costruzione e potatura su cinque nodi in fila (dove un nodo diventa davvero di troppo), confronto con il punto 1, esercizio con soluzioni.
- [figure_coalizionale.py](documentazione/studio/figure_coalizionale.py) rifà i conti e si ferma se non coincidono con le funzioni vere. Gli strumenti generici (`controlla_righe`, `tabella`...) sono passati da `figure_strategico.py` a [comune.py](documentazione/studio/comune.py).
- **Osservato:** a pari merito `minimal_set_da_shapley` segue l'ordine dei nodi solo se i valori sono davvero uguali. Con `shapley_esatto` gli arrotondamenti possono spezzare il pareggio: sulla traccia, con `v_protetti`, il set è diverso da quello della formula (sempre 13 nodi e minimale). Il codice non è stato cambiato.


### 44. Versione alternativa delle slide per la discussione (1 gennaio 2027)
- **Richiesta:** creare un altro file, con una discussione più chiara del gioco e del progetto, per confrontarlo con le slide esistenti.
- **Fatto:** `documentazione/pdf/Slide_AGT_Discussione_IT.pdf` e `Slide_AGT_Discussione.pdf`, entrambi di 15 pagine: 12 slide principali e 3 approfondimenti fuori dall'esposizione. Stile Beamer Madrid del progetto, con meno testo e blocchi senza ombre nel corpo.
- **Percorso:** esempio a stella per distinguere minimale e minimo; tre domande della traccia; scelta dei payoff e equivalenza PNE/minimale; differenze tra dinamiche e risultati BA; interpretazione dello Shapley, costruzione e potatura; confronto fra approcci; utility e capacità; effetto delle scorte; risultati, limiti ed estensioni.
- **Precisione:** garanzia BRD distinta dall'esito empirico di RM, ipotesi di grafo semplice senza cappi, un grafo per famiglia, grado/Shapley per v_archi, efficienza Shapley con v(vuoto), unmatched e copertura effettiva dopo gli acquisti.
- **Sorgenti:** due wrapper `Slide_AGT_Discussione*.tex` e corpo unico bilingue `discussione_comune.tex`, con note Beamer. `dati_discussione.py` legge i CSV originali, controlla l'esempio a stella e riproduce il welfare dell'istanza matching; `compila_discussione.ps1` compila le due lingue e rifiuta output con overfull. Non rigenera gli esperimenti esistenti.
- **Guida:** `GUIDA_Discussione.md`, percorso di esposizione con obiettivo 9:30 e passaggi da spiegare a voce. Durata ancora da verificare con prova cronometrata.
- **Controlli:** compilazione EN+IT a due passate, 0 overfull; rendering e ispezione di tutte le pagine, numeri principali confrontati con i CSV e con le funzioni del progetto. Codice applicativo, report, slide originali e cartella di consegna non modificati.


### 45. Traccia visibile, punti numerati e report allineato (1 gennaio 2027)
- **Richieste:** rendere riconoscibili i passaggi tra i punti, mostrare prima le richieste della traccia, adattare report e spiegazioni, fare commit e push. Confermato che la presentazione principale di consegna è in inglese.
- **Slide:** la slide 2 è ora «What the assignment asks» / «Che cosa chiede la traccia». La fascia in alto distingue e mette in evidenza Part 1 (Strategic game), Part 2 (Coalitional game), Part 3 (Vendor assignment). Il problema è alla slide 3; le soluzioni restano alle slide 4–11. Rimangono 12 principali e 3 approfondimenti, con obiettivo di prova 9:30.
- **Report EN+IT:** mappa iniziale richiesta → sezione, ipotesi sui grafi, garanzia BRD distinta dall'esito empirico di RM, ambito degli esperimenti, efficienza Shapley con v(vuoto), grado e formule costanti sui regolari, cardinalità minimale distinta dal minimo. Descrizione dell'assegnamento aderente al codice, limite della copertura dopo acquisti ed estensioni su scelta congiunta/equità. PDF: 12 pagine EN e 13 IT, copertina e indice inclusi.
- **Spiegazioni:** aggiornati note Beamer, GUIDA_Discussione.md, VIDEO_E_TRACCIA.md con mappa punti → slide → report, README principale e del progetto, stato dei compiti e istruzioni locali. I video già esistenti non vengono rigenerati.
- **Consegna:** prepara_consegna.sh copia la nuova presentazione inglese come Slides.pdf; le slide italiane restano supporto allo studio. Report disponibili in entrambe le lingue. La cartella di consegna e lo zip non vengono rigenerati in questa sessione.
- **Controlli:** quattro PDF compilati e riaperti, 0 overfull e riferimenti risolti; rendering controllato, testo nei limiti; esempi e numeri principali verificati contro codice e CSV; 12 note orali per lingua compilate, tempi indicativi sommati a 570 secondi; sintassi dello script di consegna verificata. Codice applicativo e risultati invariati. Restano prova cronometrata e zip definitivo.


### 46. Prefissi dei PDF della presentazione (1 gennaio 2027)
- **Richiesta:** usare [CONSEGNA] sulle slide corrette e discutere il ruolo dei grafici e degli approfondimenti A1–A3.
- **Nomi:** la nuova inglese diventa `[CONSEGNA] Slide_AGT_Discussione.pdf`; la nuova italiana `[STUDIO] Slide_AGT_Discussione_IT.pdf`. I due PDF precedenti diventano `[ARCHIVIO] Slide_AGT.pdf` e `[ARCHIVIO] Slide_AGT_IT.pdf`, conservandone i contenuti.
- **Coerenza:** aggiornati compilazione delle due versioni, compilazione dell'archivio, script dello zip, README, guida e collegamenti. I contenuti delle slide non cambiano: il confronto su quali grafici reintrodurre resta aperto con l'utente. A1–A3 sono approfondimenti fuori dai 10 minuti, non altri punti della traccia.


### 47. Presentazione di 12 slide, grafici recuperati e nessuna appendice (1 gennaio 2027)
- **Richieste:** eliminare le appendici A1–A3 e recuperare i grafici nell'esposizione. Recepito anche il commento sul titolo con «same»: il titolo introduttivo resta «What the assignment asks».
- **Fatto EN+IT:** eliminati i tre frame finali e tutta la sezione di appendice. Il PDF ora ha esattamente 12 slide e termina con le conclusioni. La numerazione della traccia rimane nella fascia superiore.
- **Grafici:** slide 8 con errore Monte Carlo delle tre funzioni, slide 9 con cardinalità BRD/FP/Shapley sulle quattro reti, slide 11 con welfare ottimo e greedy al variare delle scorte. Le figure sono PDF vettoriali rigenerati da dati_discussione.py leggendo solo i CSV originali, con etichette in inglese in entrambe le versioni. Il rapporto r delle scorte è esplicitato come obiettivo, con arrotondamento per eccesso per ogni vendor.
- **Spiegazioni:** note orali e guida aggiornate; dettagli dei criteri d'arresto e dell'assegnamento richiamati nelle note e nel report. Aggiornati mappa video/traccia, README, stato e istruzioni locali per mantenere la presentazione priva di appendici. Il report chiarisce nelle due lingue la definizione del rapporto nominale di scorta usato nel grafico.
- **Verifiche:** compilazione dei quattro PDF, riferimenti risolti e 0 overfull; rendering dei grafici, controllo di 12 pagine per lingua e assenza dei frame A1/A2/A3. Tempi della guida ancora indicativi (9:30), da provare a voce. Codice applicativo e CSV degli esperimenti invariati.


### 48. Consegna compatta collaudata, README di avvio e nuova copertina (1 gennaio 2027)
- **Richieste:** conservare app, test e `__init__.py` nel progetto ma escluderli dalla consegna; README per l'avvio; saluto finale nelle slide inglesi; copertina del report sul modello fornito, con `nodes.png`; commit e push.
- **Consegna:** nuovo `prepara_consegna.py`, richiamato anche da `prepara_consegna.sh`, con lista esplicita dei file ammessi e controllo dei percorsi prima di sostituire la sola cartella generata. Cartella e ZIP in `consegna/Alfredo_Faro_AGT_Project*`: 35 file, nessun app, test, `__init__.py`, cache o ambiente virtuale. Requirements della copia ridotto alle cinque dipendenze operative, senza cambiare quello del progetto.
- **README:** template versionato `documentazione/README_consegna.md`, copiato come `README.md` nel pacchetto. Comandi Windows, Linux e macOS con interprete esplicito della venv, senza attivazione; entry point `esperimenti.py`; spiegazione di risultati e figure già inclusi.
- **Collaudo:** ZIP estratto in una cartella temporanea, verificato che `src` sia importato come namespace dal pacchetto senza `__init__.py`, eseguito l'intero `esperimenti.py`: 240/240 convergenze e minimalità, tutti i punti e i grafici rigenerati. Verificata identità dei file fra ZIP e cartella. Moduli applicativi, app, test e CSV originali restano invariati nel repository.
- **Report EN+IT:** copertina bianca nello stile di riferimento, università/anno, titolo tra due righe, immagine originale `documentazione/report/assets/nodes.png`, progetto, autore e data. Immagine copiata senza alterarla. 13 pagine per lingua, 0 overfull. La riproducibilità precisa che i test rimangono nel repository, fuori dalla consegna compatta.
- **Slide:** aggiunta una tredicesima slide «Thanks for your attention» (italiano «Grazie per l’attenzione»). Nessuna appendice; 12 slide di contenuto più il saluto. Guida e note aggiornate a obiettivo 9:35, ancora da cronometrare. PDF EN+IT controllati, 0 overfull.


### 49. Revisione finale: grafi in input, README e report (1 gennaio 2027)
- **Richiesta:** controllare progetto e consegna, poi correggere quanto emerso.
- **Codice:** nuova `controlla_grafo` in fondo a `grafi.py`, chiamata dai tre algoritmi del punto 1, dalle funzioni `shapley_*` e da `minimal_set_da_shapley`. Grafi orientati, multigrafi e cappi sono rifiutati con un messaggio che dice come convertirli. Prima gli algoritmi potevano fare 10.000 giri senza convergere. I numeri di riga di `strategico.py` e `coalizionale.py` non cambiano, quindi link e slide di studio restano allineati.
- **README di consegna:** aggiunta la sezione «Run it on your own network», con un esempio dei tre punti.
- **Report EN+IT (§1):** percorso corretto da `progetto/src/` a `src/` e frase sugli input rifiutati. 13 pagine per lingua, 0 overfull.
- **Consegna:** cartella e ZIP rigenerati (35 file) con i risultati originali, quindi i tempi coincidono di nuovo con report e slide.
- **Controlli:** 254 test passati; dallo ZIP estratto, `esperimenti.py` riproduce tutti i CSV, tempi esclusi, e l'esempio del README funziona. Resta la prova cronometrata.
