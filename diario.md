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
  ├── demo.ipynb            percorso guidato sul grafo della traccia
  ├── tests/                controlli automatici (ogni output è un NSS minimale; PNE = minimal NSS
  │                         verificato per forza bruta sui grafi piccoli)
  ├── results/              tabelle CSV/MD dei confronti
  ├── figure/               grafi colorati, convergenza degli algoritmi, animazioni GIF della BRD
  └── data/                 grafi usati (le reti SNAP piccole, o lo script per scaricarle)
  ```
- **Da decidere:** lingua di report e slide (inglese, italiano o entrambe, come per CCN+); se includere notebook e GIF.
