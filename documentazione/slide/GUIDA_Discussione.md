# Presentazione alternativa per la discussione

Questa versione racconta le scelte del progetto attraverso le domande della traccia.
Le presentazioni originali `Slide_AGT.tex` e `Slide_AGT_IT.tex` restano il riferimento
per il confronto. Report e spiegazioni seguono ora la stessa struttura. Codice e
risultati restano invariati; la cartella di consegna va rigenerata separatamente.

- [PDF inglese, versione principale per la consegna](<../pdf/[CONSEGNA] Slide_AGT_Discussione.pdf>)
- [PDF italiano, supporto allo studio](<../pdf/[STUDIO] Slide_AGT_Discussione_IT.pdf>)
- [Sorgente italiano](Slide_AGT_Discussione_IT.tex)
- [Sorgente inglese](Slide_AGT_Discussione.tex)
- [Contenuti e note orali bilingui](discussione_comune.tex)

I nomi distinguono i ruoli: **[CONSEGNA]** è la presentazione inglese attuale,
**[STUDIO]** è il supporto italiano, **[ARCHIVIO]** identifica le presentazioni
precedenti conservate per il confronto.

## Percorso per una prova da 9 minuti e 30 secondi

È un obiettivo di prova, da verificare parlando con il cronometro. Le pause per
indicare le figure fanno parte del tempo. Gli approfondimenti A1–A3 restano fuori
dall'esposizione principale e servono alle domande.

| Slide | Tempo | Cosa deve capire chi ascolta |
|---|---:|---|
| 1. Titolo | 0:20 | Si parte dalla copertura della rete e si arriva all'acquisto dei servizi. |
| 2. Che cosa chiede la traccia | 0:40 | I tre punti e i risultati richiesti. La numerazione corrisponde alla fascia di navigazione delle slide successive. |
| 3. Il problema | 0:40 | La stella si può coprire con il centro o con tutte le foglie. Entrambi gli insiemi sono minimali. |
| 4. Il payoff | 0:55 | Il vincolo 0 < c < α produce esattamente il comportamento desiderato. |
| 5. Gli equilibri | 0:55 | Le condizioni locali di equilibrio danno copertura e assenza di ridondanza. Il potenziale giustifica la BRD. |
| 6. Le dinamiche | 1:00 | Il modo di aggiornare le azioni influenza tempo e dimensione dell'equilibrio raggiunto. |
| 7. Il contributo dei nodi | 1:00 | Lo Shapley è un contributo marginale medio. L'additività rende immediata la formula per gli archi. |
| 8. Dalla classifica al set | 0:55 | La classifica guida l'ordine. Costruzione e potatura garantiscono la minimalità. |
| 9. Il confronto | 0:50 | Sulle reti irregolari esaminate la priorità per grado aiuta. I risultati riguardano un esemplare per famiglia. |
| 10. I vendor | 0:55 | La utility è una scelta di modello. La capacità rende interdipendenti gli acquisti. |
| 11. La scarsità | 0:50 | A dati uguali, le scorte riducono welfare e serviti. Unmatched è ammesso dalla traccia. |
| 12. Risultati ed estensioni | 0:30 | I tre punti hanno garanzie diverse e suggeriscono sviluppi precisi. |
| **Totale principale** | **9:30** | **30 secondi di margine rispetto ai 10 minuti.** |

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

**Dalla classifica alla validità.** La stella rende intuitiva la scelta del centro,
ma non è la dimostrazione generale. Sottolinea che la procedura funziona anche con
classifiche diverse: lo Shapley influenza la qualità della scelta, la potatura ne
certifica la minimalità. Non promettere il vertex cover minimo.

**Dal set agli acquisti.** «Finora ho deciso dove vorrei mettere le protezioni.
Ora verifico quali servizi possono acquistare quei nodi». Spiega prima perché
senza capacità ognuno può scegliere da solo. La contesa per gli articoli motiva
poi l'assegnamento centrale.

**Dai risultati alle estensioni.** La slide 11 mostra gli stessi giocatori, budget,
prezzi e livelli nei due casi. La differenza deriva solo dalle scorte. Unmatched
è un esito consentito dalla traccia: dopo gli acquisti non è garantita la copertura
effettiva della rete. Questa osservazione motiva la scelta congiunta di set e vendor.
La penalizzazione dei budget bassi motiva invece il confronto con obiettivi di equità.

## Precisioni da mantenere all'orale

- La BRD termina grazie al potenziale. Per RM le 240/240 convergenze complessive
  costituiscono un risultato empirico del confronto, non un teorema generale di
  convergenza di RM ai PNE. Per il criterio d'arresto si veda A1.
- I 20 seed delle dinamiche agiscono su un grafo fissato per famiglia. Non sono
  20 grafi diversi. I tempi nelle tabelle sono quelli dei risultati originali.
- Con `v_archi`, ordinare per Shapley equivale esattamente a ordinare per grado.
  Nei grafi regolari questa formula è costante. `v_copertura` può distinguere nodi
  dello stesso grado e non va confusa con le due formule chiuse.
- Gli insiemi dei primi due punti sono minimali. Il matching ottimizza la somma
  delle utility per un set già fissato e non garantisce di servire ogni guardia.
- Il numero di test descrive controlli implementati. Le dimostrazioni restano
  necessarie per le garanzie generali.

## Approfondimenti pronti per le domande

La **A** di A1, A2 e A3 significa **Appendix**, cioè appendice. Sono le tre slide
successive alle 12 principali: si aprono se servono per rispondere alle domande.
Non sono altri tre giochi o altre consegne da esporre nei 10 minuti.

- **A1:** perché il semplice profilo PNE non basta come criterio d'arresto per FP e RM.
- **A2:** formula di `v_protetti`, calcolo esatto e Monte Carlo, nodi isolati ed efficienza
  generale `somma(phi) = v(V) - v(vuoto)`.
- **A3:** riduzione del matching con capacità a caselle, opzioni unmatched e confronto
  con l'ottimo per forza bruta.

## Rigenerazione

Dalla cartella `documentazione/slide`:

```powershell
powershell -ExecutionPolicy Bypass -File .\compila_discussione.ps1
```

Lo script usa l'ambiente Python del progetto, controlla i numeri contro i CSV
originali e compila entrambe le lingue con due passate LaTeX. I dati generati e i
file intermedi rimangono in `build/`. I soli PDF copiati in `documentazione/pdf/`
sono `[STUDIO] Slide_AGT_Discussione_IT.pdf` e `[CONSEGNA] Slide_AGT_Discussione.pdf`.

Le traduzioni risiedono nello stesso corpo `discussione_comune.tex`, così un
intervento sui contenuti può aggiornare italiano e inglese nello stesso punto.
Le note Beamer contengono suggerimenti orali per ogni slide principale e restano
nascoste nel PDF destinato alla proiezione.
