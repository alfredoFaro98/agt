# Progetto AGT 2026/27

**Consegna: 3 gennaio 2027.** Piano giorno per giorno in `pianificazione.gan` (GanttProject).

## Stato dei compiti (leggere per primo)
La tabella completa è in `STATO_COMPITI.md`, importata qui sotto: una riga per ogni consegna della traccia (S = punto 1, C = punto 2, M = punto 3, R = osservazioni, X = fuori traccia), con le colonne "Cosa abbiamo fatto", "Dove" e "Fatto" (✅ 🟡 ⬜).

- A inizio sessione: `git pull`, poi si riparte dalla tabella.
- **A fine di ogni lavoro** (richiesta dell'utente del 25/12): si aggiorna `STATO_COMPITI.md` e il diario, **si mostra la tabella nella risposta finale** (cosa è fatto e cosa manca rispetto a tutto il progetto, come nei progetti NAI in `Desktop\Neuro`), poi commit e push.

@STATO_COMPITI.md

## Regole
- **Slide** in `documentazione/slide/` (beamer Madrid come i progetti NAI): `Slide_AGT.tex` (inglese) e `Slide_AGT_IT.tex` (italiano), stesse slide. **Ogni modifica va fatta in entrambe nello stesso momento**, poi `sh compila.sh` (le compila insieme in `documentazione/pdf/[ARCHIVIO] Slide_AGT*.pdf`) e si controllano le pagine e gli overfull. I testi delle figure restano in inglese anche nella versione italiana.
- **Versione per la discussione (1/1):** `Slide_AGT_Discussione.tex` e `_IT.tex` sono wrapper del corpo bilingue `discussione_comune.tex`. Si compilano con `powershell -ExecutionPolicy Bypass -File documentazione/slide/compila_discussione.ps1`. **La consegna delle slide è in inglese** (confermato dall’utente il 1/1); l’italiano è supporto allo studio. Mantenere slide 2 con le richieste della traccia e fascia dei punti 1/2/3. **Nessuna appendice né slide A1/A2/A3** (richiesta dell’utente del 1/1): 13 slide totali: 12 di contenuto più il saluto finale «Thanks for your attention» (richiesta dell’utente del 1/1). Grafici Monte Carlo, confronto e capacità nelle slide 8, 9 e 11. I PDF nuovi usano `[CONSEGNA] Slide_AGT_Discussione.pdf` (inglese) e `[STUDIO] Slide_AGT_Discussione_IT.pdf`. Gli originali usano `[ARCHIVIO] Slide_AGT*.pdf` e restano per il confronto. Report e spiegazioni vanno tenuti coerenti con questa struttura.
- **Report** in `documentazione/report/`: `Report_AGT.tex` (inglese) e `Report_AGT_IT.tex` (italiano), stesso contenuto e preambolo comune `stile_report.tex`. Stessa regola delle slide: ogni modifica in entrambe, poi `sh compila.sh` (→ `documentazione/pdf/[CONSEGNA] Report_AGT*.pdf`), controllo delle pagine e degli overfull. Ogni numero viene da `progetto/results/`.
- **Solo l'obbligatorio della traccia**: niente lavoro facoltativo (reti SNAP, notebook, GIF, vertex cover minimo). Extra tenuti per scelta dell'utente: l'interfaccia Streamlit e il video di ripasso (`video/`, 26/12), che è solo per uso personale: non va nello zip né nelle slide.
- **Video**: raccontati come una storia, senza dare nulla per scontato (richiesta dell'utente del 26/12): metafora della città con strade e guardie, una sola idea per volta, termini dell'esame solo dopo che l'idea si è vista. I video sono uno stack da guardare in sequenza (27/12): ognuno ha un'introduzione (dove siamo, che cosa si capirà) e una conclusione (che cosa si è imparato, domanda che porta al successivo), in `video/cornici.py`. Ogni video dice a quale richiesta della traccia risponde (27/12): frase vera all'inizio, etichetta in alto durante il video, spunta e risposta alla fine; testi in `video/consegne.py`, controllati contro `traccia-progetto.tex`. Sorgenti in `video/`, ambiente Manim in `D:/Manim/venv`, MP4 in `D:/Manim/video/` (fuori dal repository, su C: c'è poco spazio). I dati vengono sempre da `progetto/src`, mai scritti a mano.
- Codice in `progetto/` (ambiente `progetto/.venv`, fuori dal repository); tutto quello che si fa va commentato nel codice e annotato in `diario.md`.
- **Consegna compatta (1/1):** `python prepara_consegna.py` (wrapper `prepara_consegna.sh`) genera cartella e ZIP. Conservare app, test e `__init__.py` nel repository ma escluderli dalla consegna. README dedicato in `documentazione/README_consegna.md`, avvio da `esperimenti.py`, cinque sole dipendenze operative. Verificare sempre l’avvio dalla copia estratta senza `__init__.py`.
- **Copertina report (1/1):** fondo bianco, università e anno in alto, titolo tra due righe orizzontali, immagine originale `documentazione/report/assets/nodes.png`, progetto, autore e data in basso. Stesso layout nelle due lingue.
- Il repository è pubblico: il PDF originale della traccia (`AGT_Project_2026.pdf`) non si carica.
- Niente pubblicazioni su claude.ai Artifacts: tutto resta in locale.
