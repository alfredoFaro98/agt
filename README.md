# Algorithmic Game Theory — appunti e progetto

Appunti in italiano del corso di Algorithmic Game Theory (Università della Calabria, a.a. 2026/2027), in vista dell'appello di gennaio. Sono la traduzione e la rispiegazione delle lezioni del docente, teoria e laboratori insieme.

Tutti i PDF generati stanno in [`documentazione/pdf/`](documentazione/pdf/):

- [`guida-studio.pdf`](documentazione/pdf/guida-studio.pdf): **da leggere per primo**. Come studiare dagli appunti e mappa del corso, in due pagine
- un PDF per ogni lezione, `lezione-NN-nome.pdf`
- [`main.pdf`](documentazione/pdf/main.pdf): tutte le lezioni in un unico documento
- [`project.pdf`](documentazione/pdf/project.pdf): documento di lavoro per il progetto d'esame (metodo, idee, domande aperte, decisioni)

Per esercitarsi: doppio clic su **`Avvia quiz.bat`** nella cartella principale, che apre [`quiz/index.html`](quiz/) nel browser predefinito (non serve installare nulla). Domande divise per lezione con spiegazione e rimando alla sezione degli appunti, più esercizi di calcolo con numeri sempre nuovi; le domande sbagliate si possono ripetere.

| Lezione | Argomento | Laboratorio |
|---|---|---|
| 1 | Introduzione all'AGT, giochi combinatori | Minimax e alpha-beta per il tris |
| 2 | Teoria dell'utilità (VNM, rischio) | Battaglia navale e ricerca bayesiana |
| 3 | Giochi non cooperativi (Nash, minimax) | Best response, minimax con PL, label propagation |
| 4 | Esistenza e complessità degli equilibri, equilibri correlati, apprendimento | Equilibri correlati con PL, fictitious play, regret matching |
| 5 | Giochi coalizionali (core, nucleolo, Shapley) | Core e valore di Shapley |
| 6 | Giochi coalizionali: aspetti computazionali (aeroporto, ISG, MC-Nets, Monte Carlo) | Shapley esatto per classi speciali, rappresentazioni compatte e Monte Carlo |
| 7 | Scelta sociale, Condorcet e Arrow | Sistemi di voto, Schulze e PageRank |
| 8 | Matching: serial dictatorship, TTC, Gale–Shapley, flussi | Matching stabile e min-cost flow con NetworkX |
| 9 | Mechanism design: incentivi, aste, Groves e VCG | Aste combinatorie e acquisto di un cammino |

## Presentazione e report del progetto

La nuova presentazione per la discussione è in
[inglese](<documentazione/pdf/[CONSEGNA] Slide_AGT_Discussione.pdf>), lingua principale di
consegna, con [supporto italiano](<documentazione/pdf/[STUDIO] Slide_AGT_Discussione_IT.pdf>).
Contiene 13 slide: 12 di contenuto e un saluto finale. La slide 2 presenta la traccia,
poi una fascia distingue punto 1 (gioco strategico), punto 2 (gioco coalizionale)
e punto 3 (assegnazione ai vendor). Tre grafici mostrano errore Monte Carlo,
confronto tra approcci e welfare al variare delle scorte. La [guida all’esposizione](documentazione/slide/GUIDA_Discussione.md)
collega slide, passaggi orali e tempi indicativi.

Il [report inglese](documentazione/pdf/[CONSEGNA]%20Report_AGT.pdf) e la
[versione italiana](documentazione/pdf/[CONSEGNA]%20Report_AGT_IT.pdf) seguono gli
stessi tre punti e ne precisano garanzie e limiti. Le slide originali restano
disponibili per il confronto. La consegna compatta e il relativo ZIP si rigenerano con `python prepara_consegna.py`
(o `sh prepara_consegna.sh`). Il [README dedicato](documentazione/README_consegna.md)
viene copiato nella cartella consegnata. App, suite di test e `__init__.py` restano
nel repository e sono esclusi dal pacchetto, insieme alle dipendenze di sviluppo.

## Struttura

```
documentazione/              il LaTeX che scriviamo noi
  lezioni/
    01-introduzione/lezione.tex
    02-utilita/lezione.tex        una cartella per lezione
    ...
  pdf/                            tutti i PDF generati
  main.tex                        unisce tutte le lezioni
  project.tex                     documento del progetto
  guida-studio.tex                guida grafica allo studio
  preambolo.tex                   stile comune (font, colori, box, codice)
  lezione-standalone.tex          wrapper per i PDF di singola lezione
  compila.ps1                     script di compilazione
  esempi/                         codice eseguibile dei laboratori 8 e 9

quiz/                        applicativo dei quiz
  index.html, app.js, motore.js   interfaccia e calcoli
  banche/NN-nome.js               una banca di domande per lezione
  test/                           collaudo: node quiz/test/verifica.js,
                                  poi python quiz/test/verifica_generatori.py

lessons/                     slide del docente
labs/
  01-minimax/                     notebook del laboratorio 1
  02-battleship/                  notebook e slide del laboratorio 2
    papers/                       paper di supporto
  03-non-cooperativi/             notebook e slide del laboratorio 3
  04-learning-in-games/           notebook del laboratorio 4
  05-coalizionali/                notebook e slide del laboratorio 5
  06-coalizionali-2/              notebook e slide del laboratorio 6
  07-scelta-sociale/              notebook e slide del laboratorio 7
  08-matching/                    notebook e slide del laboratorio 8
  09-mechanism-design/            notebook e slide del laboratorio 9
```

Lezioni e laboratori usano la stessa convenzione per i nomi delle cartelle:
`NN-nome`, con `NN` uguale al numero della lezione.

`lessons/` e `labs/` contengono materiale del docente e non sono nel repository:
vanno messi a mano in locale.

I materiali aggiunti il 5 dicembre sono stati integrati nelle lezioni 8 e 9,
con esempi svolti, chiarimenti sui refusi delle slide e laboratori verificati.
I due archivi OneDrive e il PDF duplicato della lezione 8 sono stati rimossi
dalla cartella principale dopo aver verificato che ogni file avesse una copia
identica in `lessons/` o `labs/`. Il materiale del docente rimane disponibile
in queste cartelle locali.

Per riprodurre i nuovi laboratori dalla cartella principale:

```powershell
python documentazione/esempi/08-matching.py
python documentazione/esempi/09-vcg.py
```

Serve `networkx`, già elencato nelle dipendenze. I notebook originali restano
vuoti per esercitarsi; le soluzioni eseguibili sono nei file indicati sopra.

Per aggiungere una lezione: creare `documentazione/lezioni/NN-nome/lezione.tex`
e includerlo in `main.tex`. Il PDF singolo lo genera `compila.ps1` da solo,
leggendo il nome della cartella. Per il quiz: aggiungere `quiz/banche/NN-nome.js`
e una riga `<script>` in `quiz/index.html`, poi lanciare i due test.

## Compilazione

Dipendenze e istruzioni di installazione sono in [`requirements.txt`](requirements.txt).

```powershell
cd documentazione
powershell -File compila.ps1                 # tutto: lezioni, main, project, guida
powershell -File compila.ps1 lezioni         # solo i PDF delle singole lezioni
powershell -File compila.ps1 02              # solo la lezione 02
powershell -File compila.ps1 project         # solo project.pdf
powershell -File compila.ps1 guida-studio    # solo la guida allo studio
```
