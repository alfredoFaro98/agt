# Presentazione alternativa per la discussione

Questa versione racconta le scelte del progetto attraverso le domande della traccia.
Le presentazioni originali `Slide_AGT.tex` e `Slide_AGT_IT.tex` restano il riferimento
per il confronto. Report e spiegazioni seguono ora la stessa struttura. Codice e
risultati restano invariati; la cartella di consegna e lo ZIP si rigenerano con `python prepara_consegna.py`.

- [PDF inglese, versione principale per la consegna](<../pdf/[CONSEGNA] Slide_AGT_Discussione.pdf>)
- [PDF italiano, supporto allo studio](<../pdf/[STUDIO] Slide_AGT_Discussione_IT.pdf>)
- [Sorgente italiano](Slide_AGT_Discussione_IT.tex)
- [Sorgente inglese](Slide_AGT_Discussione.tex)
- [Contenuti e note orali bilingui](discussione_comune.tex)

I nomi distinguono i ruoli: **[CONSEGNA]** è la presentazione inglese attuale,
**[STUDIO]** è il supporto italiano, **[ARCHIVIO]** identifica le presentazioni
precedenti conservate per il confronto.

## Percorso per una prova da 9 minuti e 35 secondi

È un obiettivo di prova, da verificare parlando con il cronometro. Le pause per
indicare le figure fanno parte del tempo. Il PDF contiene 13 slide: 12 di contenuto
e un saluto finale. I dettagli tecnici sono nel report e nelle note orali.

| Slide | Tempo | Cosa deve capire chi ascolta |
|---|---:|---|
| 1. Titolo | 0:20 | Si parte dalla copertura della rete e si arriva all'acquisto dei servizi. |
| 2. Che cosa chiede la traccia | 0:40 | I tre punti e i risultati richiesti. La numerazione corrisponde alla fascia di navigazione delle slide successive. |
| 3. Il problema | 0:40 | La stella si può coprire con il centro o con tutte le foglie. Entrambi gli insiemi sono minimali. |
| 4. Il payoff | 0:55 | Il vincolo 0 < c < α produce esattamente il comportamento desiderato. |
| 5. Gli equilibri | 0:55 | Le condizioni locali di equilibrio danno copertura e assenza di ridondanza. Il potenziale giustifica la BRD. |
| 6. Le dinamiche | 1:00 | Il modo di aggiornare le azioni influenza tempo e dimensione dell'equilibrio raggiunto. |
| 7. Il contributo dei nodi | 1:00 | Lo Shapley è un contributo marginale medio. L'additività rende immediata la formula per gli archi. |
| 8. Dallo Shapley al set | 0:55 | Grafico dell’errore Monte Carlo. La classifica guida l’ordine, costruzione e potatura garantiscono minimalità anche con punteggi stimati. |
| 9. Il confronto | 0:50 | Grafico BRD/FP/Shapley sulle quattro reti: medie e risultato deterministico sono distinti; un esemplare per famiglia. |
| 10. I vendor | 0:55 | La utility è una scelta di modello. La capacità rende interdipendenti gli acquisti. |
| 11. La scarsità | 0:50 | Curva welfare/scorte: ottimo e greedy, medie su 80 istanze; il budget continua a escludere nodi. |
| 12. Risultati ed estensioni | 0:30 | I tre punti hanno garanzie diverse e suggeriscono sviluppi precisi. |
| 13. Saluto finale | 0:05 | Thanks for your attention. |
| **Totale** | **9:35** | **25 secondi di margine rispetto ai 10 minuti.** |

## Come collegare le slide a voce

La **slide 2** presenta le consegne. Nelle slide 4–6 la fascia evidenzia
**Part 1: Strategic game**, nelle slide 7–9 **Part 2: Coalitional game** e nelle
slide 10–11 **Part 3: Vendor assignment**. Le etichette italiane sono equivalenti.
Il punto 3 è un problema di assegnamento del planner, quindi non viene chiamato
"gioco 3".

All'inizio del punto 1: «Rispondo alla prima richiesta: definire gli incentivi
che rendono gli equilibri esattamente gli insiemi minimali».
All'inizio del punto 2: «Passo alla seconda richiesta: valutare i gruppi e usare
lo Shapley per scegliere un insieme minimale».
All'inizio del punto 3: «Rispondo all'ultimo punto: dato l'insieme scelto,
assegnare i vendor massimizzando il welfare».

**Dal problema al payoff.** Dopo la stella: «Ora voglio ottenere un insieme
minimale facendo decidere ai nodi individualmente. Quale costo li induce a farlo?»

**Dal payoff all'equilibrio.** Usa prima la tabella dei tre confronti di payoff.
Poi chiedi: «Che cosa deve essere vero quando nessuno vuole più cambiare?»
Nella slide 5 indica separatamente i nodi fuori e quelli dentro. Evita di leggere
una dimostrazione formale parola per parola.

**Dall'equilibrio alle dinamiche.** «Sapere che un equilibrio esiste non decide
quale troveremo. Le tre dinamiche usano informazioni diverse». Per il FP spiega
la moneta dell'inerzia: rompe la simmetria degli aggiornamenti simultanei.
La tabella della slide 6 confronta cardinalità e tempi dello stesso esperimento.

**Dalle dinamiche alle coalizioni.** «Posso anche attribuire un valore ai gruppi
e misurare quanto ogni nodo contribuisce alla copertura». Sullo Shapley parti
dall'ordine di arrivo. La formula d/2 viene dopo, come conseguenza dell'additività.

**Dalla classifica alla validità.** Nella slide 8 indica il grafico Monte Carlo:
più campioni riducono l’errore dello Shapley con andamento compatibile con 1/√N.
Le tre curve riguardano funzioni caratteristiche diverse. La precisione della
classifica influenza quale set otteniamo; costruzione e potatura garantiscono la
minimalità anche con punteggi rumorosi. Non promettere il vertex cover minimo.

**Dal set al confronto.** Nella slide 9 mostra le quattro reti e leggi le etichette
sulle barre. Shapley usa la formula per gli archi, quindi il suo ordine coincide
con il grado. BRD e FP riportano medie su 20 seed. Il grafico usa un asse con base
zero. La regolarità rende costanti le formule chiuse, ma non ogni possibile
Shapley value.

**Dal set agli acquisti.** «Finora ho deciso dove vorrei mettere le protezioni.
Ora verifico quali servizi possono acquistare quei nodi». Spiega prima perché
senza capacità ognuno può scegliere da solo. La contesa per gli articoli motiva
poi l'assegnamento centrale.

**Dai risultati alle estensioni.** La slide 11 varia le scorte mantenendo fissi
budget, prezzi e livelli all’interno di ogni istanza. Riassume 20 istanze per
ciascuna delle quattro reti. Il rapporto r è un obiettivo di scorta: ogni vendor
ha ceil(r·|S|/5) articoli. A r=1 il welfare ottimo è circa il 70% dell’illimitato,
a r=1.5 circa l’81%. Il planner supera il greedy; circa il 16% rimane escluso per
budget. Unmatched è consentito e la copertura effettiva non è garantita dopo gli
acquisti. Questo motiva la scelta congiunta di set/vendor e gli obiettivi di equità.

## Precisioni da mantenere all'orale

- La BRD termina grazie al potenziale. Per RM le 240/240 convergenze complessive
  costituiscono un risultato empirico del confronto, non un teorema generale di
  convergenza di RM ai PNE. I criteri d’arresto sono spiegati nel report §2.3.
- I 20 seed delle dinamiche agiscono su un grafo fissato per famiglia. Non sono
  20 grafi diversi. I tempi nelle tabelle sono quelli dei risultati originali.
- Con `v_archi`, ordinare per Shapley equivale esattamente a ordinare per grado.
  Nei grafi regolari questa formula è costante. `v_copertura` può distinguere nodi
  dello stesso grado e non va confusa con le due formule chiuse.
- Gli insiemi dei primi due punti sono minimali. Il matching ottimizza la somma
  delle utility per un set già fissato e non garantisce di servire ogni guardia.
- Il numero di test descrive controlli implementati. Le dimostrazioni restano
  necessarie per le garanzie generali.

## Grafici e dettagli del modello

- **Slide 8:** errore Monte Carlo per le tre funzioni, sulla rete della traccia e
  mediato su 10 seed. I numeri provengono da `coalizionale_monte_carlo.csv`.
- **Slide 9:** confronto delle cardinalità BRD/FP/Shapley sulle quattro reti,
  da `coalizionale_confronto.csv`.
- **Slide 11:** welfare dell’ottimo e del greedy rispetto alle scorte, da
  `matching_capacita.csv`.

Il report conserva i dettagli completi: criteri d’arresto nel §2.3, formule
Shapley e precisione del Monte Carlo nel §3, riduzione dell’assegnamento nel §4.2.
Le note delle slide 6 e 10 ricordano rispettivamente arresto assorbente e caselle
per gli articoli. La slide 12 conclude i contenuti. La slide 13 ringrazia il pubblico.

## Rigenerazione

Dalla cartella `documentazione/slide`:

```powershell
powershell -ExecutionPolicy Bypass -File .\compila_discussione.ps1
```

Lo script usa l'ambiente Python del progetto, controlla i numeri e rigenera i tre grafici PDF dai CSV
originali, poi compila entrambe le lingue con due passate LaTeX. I dati generati e i
file intermedi rimangono in `build/`. I soli PDF copiati in `documentazione/pdf/`
sono `[STUDIO] Slide_AGT_Discussione_IT.pdf` e `[CONSEGNA] Slide_AGT_Discussione.pdf`.

Le traduzioni risiedono nello stesso corpo `discussione_comune.tex`, così un
intervento sui contenuti può aggiornare italiano e inglese nello stesso punto.
Le note Beamer contengono suggerimenti orali per ogni slide principale e restano
nascoste nel PDF destinato alla proiezione.
