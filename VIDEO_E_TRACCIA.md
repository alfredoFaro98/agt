# Video, traccia e codice

Per ogni video: a che punto della traccia siamo, che cosa risolviamo e dove si trova nel codice. I video si guardano in ordine e stanno solo sul PC, in `D:/Manim/video/`.
Le sigle (S1, C1, M1...) sono quelle di [STATO_COMPITI.md](STATO_COMPITI.md). I link al codice portano alla riga della funzione (righe aggiornate al 29/12/2026).

| Video | A che punto della traccia siamo | Che cosa chiede la traccia | Che cosa risolviamo | Nel codice: dove e che cosa abbiamo fatto |
|---|---|---|---|---|
| **1.** [La città che si organizza da sola](file:///D:/Manim/video/1_S0_Storia.mp4) | Introduzione e **punto 1**, richieste S1 e S2 | Mettere in sicurezza la rete, definire un gioco e i suoi payoff | I nodi sono i giocatori. La guardia costa mezza moneta, ogni propria strada buia una. Con queste regole gli equilibri sono proprio i set minimali | **Problema** · [`is_security_set`](progetto/src/grafi.py#L121) controlla che ogni arco abbia almeno un estremo nel set; [`is_minimal`](progetto/src/grafi.py#L139) controlla anche che nessun nodo sia di troppo<br><br>**S1** · Ogni nodo sceglie 1 (entra nel set) o 0 (resta fuori). [`is_pure_nash`](progetto/src/strategico.py#L220) controlla se nessuno vuole cambiare. La dimostrazione che equilibri e set minimali coincidono è scritta in testa a [`strategico.py`](progetto/src/strategico.py#L1); [`test_pne_coincidono_con_i_minimal_set`](progetto/tests/test_strategico.py#L48) la verifica provando tutti i profili su grafi piccoli<br><br>**S2** · [`payoff_azione`](progetto/src/strategico.py#L187) calcola il payoff: −c se il nodo entra, −α per ogni vicino fuori se resta fuori, con [`C`](progetto/src/strategico.py#L70) = 0,5 e [`ALFA`](progetto/src/strategico.py#L71) = 1. [`best_response`](progetto/src/strategico.py#L206) sceglie l'azione che conviene |
| **2.** [La partita vera, nodo per nodo](file:///D:/Manim/video/2_S3_BRD.mp4) | **Punto 1**, richiesta S3 | Trovare un Pure Nash Equilibrium | La Best Response Dynamics lo trova sulla rete della traccia: 13 nodi in 2 giri. Poi controlliamo che nessuno voglia cambiare e che nessun nodo sia di troppo | **S3** · [`best_response_dynamics`](progetto/src/strategico.py#L264) fa passare i nodi uno alla volta, in ordine casuale, alla mossa migliore; si ferma dopo un giro senza cambi<br><br>[`potenziale`](progetto/src/strategico.py#L229) è il numero Φ del video: sale a ogni mossa, quindi l'algoritmo si ferma sempre ([`test_potenziale_esatto`](progetto/tests/test_strategico.py#L80))<br><br>[`grafo_traccia`](progetto/src/grafi.py#L47) costruisce la rete della figura; [`brd_sulla_traccia`](progetto/esperimenti.py#L77) esegue la partita e salva la figura |
| **3.** [Tre modi di decidere](file:///D:/Manim/video/3_S4_TreModi.mp4) | **Punto 1**, richiesta S4: **il punto 1 è finito** | Confrontare Best Response Dynamics, Fictitious Play e Regret Matching | Negli esperimenti tutti e tre arrivano a un equilibrio: 240 esecuzioni su 240. La BRD è la più veloce; gli altri due a volte usano meno guardie (circa 45 contro 50 sulle reti Barabási-Albert) | **S4** · [`fictitious_play`](progetto/src/strategico.py#L318): ogni nodo risponde alla frequenza con cui i vicini sono entrati finora (il quaderno), con l'inerzia (la moneta) per non oscillare<br><br>[`regret_matching`](progetto/src/strategico.py#L408): ogni nodo cambia con una probabilità proporzionale al rimpianto accumulato<br><br>[`confronto_algoritmi_strategici`](progetto/esperimenti.py#L97): 3 algoritmi × 4 grafi × 20 seed = 240 partite; risultati in [`strategico_confronto.md`](progetto/results/strategico_confronto.md) |
| **4.** [Chi conta di più?](file:///D:/Manim/video/4_C_Merito.mp4) | **Punto 2**, richieste C1-C6: **il punto 2 è finito** | Definire un gioco coalizionale e una characteristic function, calcolare lo Shapley value, usarlo per ottenere un set minimale, confrontare con il punto 1 | Tre modi di dare un voto a un gruppo. Lo Shapley value misura il merito di ogni nodo, e dalla classifica si ricava un set minimale: 45 guardie sulla rete Barabási-Albert esaminata. Sulla rete della traccia, contando le strade, sono tutti pari merito e la classifica non aiuta | **C1** · I giocatori sono i nodi, una coalizione è un insieme di nodi. [`FunzioneCaratteristica`](progetto/src/coalizionale.py#L83) rappresenta il voto dato a ogni coalizione<br><br>**C2** · [`V_COPERTURA`](progetto/src/coalizionale.py#L157) vale 1 se la coalizione è un security set, 0 altrimenti; [`V_ARCHI`](progetto/src/coalizionale.py#L199) conta gli archi coperti e dice quanto manca<br><br>**C3** · Terza funzione: [`V_PROTETTI`](progetto/src/coalizionale.py#L269) conta i nodi protetti. Grazie all'additività le ultime due hanno una formula veloce ([`shapley_formula`](progetto/src/coalizionale.py#L320)); [`somma`](progetto/src/coalizionale.py#L282) combina più funzioni<br><br>**C4** · [`shapley_esatto`](progetto/src/coalizionale.py#L331) usa tutte le 2ⁿ coalizioni; [`shapley_monte_carlo`](progetto/src/coalizionale.py#L373) fa la media su ordini di arrivo casuali<br><br>**C5** · [`minimal_set_da_shapley`](progetto/src/coalizionale.py#L418) aggiunge i nodi dal merito più alto finché tutto è coperto, poi toglie quelli di troppo<br><br>**C6** · [`confronto_coalizionale_strategico`](progetto/esperimenti.py#L313) mette insieme i metodi dei punti 1 e 2; risultati in [`coalizionale_confronto.md`](progetto/results/coalizionale_confronto.md) |
| **5.** [Le guardie vanno a fare spese](file:///D:/Manim/video/5_M_Negozi.mp4) | **Punto 3**, richieste M1-M5: **il punto 3 è finito** | Definire una utility e massimizzare il social welfare, con articoli infiniti e poi limitati | Il voto a ogni acquisto è metà qualità e metà budget che resta. Con articoli infiniti ognuno prende il vendor migliore che può permettersi; con articoli limitati il risolutore di assegnamento trova la somma più alta | **M1** · [`genera_istanza`](progetto/src/matching.py#L99) estrae budget e prezzi da 1 a 100 e security level da 1 a 10<br><br>**M2** · [`utility`](progetto/src/matching.py#L127) = 0,5 · livello/10 + 0,5 · (1 − prezzo/budget); se il prezzo supera il budget la coppia è incompatibile ([`compatibile`](progetto/src/matching.py#L122))<br><br>**M3** · [`social_welfare`](progetto/src/matching.py#L150) somma le utility. [`test_caso_1_ottimo`](progetto/tests/test_matching.py#L92) e [`test_caso_2_ottimo`](progetto/tests/test_matching.py#L85) confrontano le soluzioni con tutte quelle possibili su istanze piccole; [`assegna_greedy`](progetto/src/matching.py#L240) è il «chi prima arriva»<br><br>**M4** · [`assegna_capacita_infinita`](progetto/src/matching.py#L189): ognuno prende il vendor compatibile con la utility più alta<br><br>**M5** · [`assegna_capacita_limitata`](progetto/src/matching.py#L208): ogni articolo diventa una casella, si aggiungono le caselle «resto senza» e il risolutore di assegnamento (`linear_sum_assignment` di SciPy) trova l'ottimo |

## Mappa della discussione e del report

La versione principale delle slide per la consegna è **in inglese**:
[Slide_AGT_Discussione.pdf](<documentazione/pdf/[CONSEGNA] Slide_AGT_Discussione.pdf>).
La [versione italiana](<documentazione/pdf/[STUDIO] Slide_AGT_Discussione_IT.pdf>) e la
[guida all’esposizione](documentazione/slide/GUIDA_Discussione.md) servono per prepararsi.
La slide 2 elenca le richieste della traccia. La fascia in alto evidenzia il punto
corrente nelle slide di soluzione, con la stessa numerazione del report. Il PDF
ha 13 slide complessive: 12 di contenuto e il saluto finale. I grafici sono alle slide
8 (Monte Carlo), 9 (confronto) e 11 (welfare e scorte).

| Richiesta | Slide della discussione | Report | Che cosa dimostriamo o confrontiamo |
|---|---|---|---|
| Traccia e problema | 2–3 | §1 | I tre risultati richiesti e la distinzione tra minimale e minimo. |
| **Punto 1: gioco strategico** | **4–6** | **§2** | Payoff, PNE equivalenti agli insiemi minimali, potenziale e confronto tra dinamiche. |
| **Punto 2: gioco coalizionale** | **7–9** | **§3** | Funzioni caratteristiche, Shapley, costruzione e potatura, confronto con il punto 1. |
| **Punto 3: assegnazione ai vendor** | **10–11** | **§4** | Utility, ottimo con scorte illimitate o limitate, nodi senza servizio. |
| Risultati, limiti ed estensioni e saluto | 12–13 | §5–6 | Riproducibilità, ambito degli esperimenti, copertura finanziabile ed equità. |

**Precisioni per la discussione.** Il potenziale garantisce la terminazione della
BRD. Le 240/240 convergenze sono l’esito degli esperimenti; la garanzia generale di
RM sugli equilibri correlati non prova da sola l’assorbimento in un PNE. I 20 seed
variano gli algoritmi su **un grafo fissato per famiglia**. Le due formule Shapley
sono costanti sui grafi regolari, mentre `v_copertura` può distinguere nodi dello
stesso grado. I modelli assumono grafi semplici non orientati senza cappi.

Il punto 3 ammette unmatched. Se soltanto i nodi abbinati ricevono protezione,
rimuoverne anche uno dall’insieme minimale scelto fa perdere la copertura:
l’assegnamento massimizza il welfare del modello, ma non garantisce una copertura
finanziata. Le due estensioni discusse sono la scelta congiunta di set e vendor e
un confronto con obiettivi di equità. I video esistenti non vengono rigenerati.

## Che cosa resta fuori dai video

| Richiesta della traccia | Stato | Nel codice: dove e che cosa abbiamo fatto |
|---|---|---|
| R1, codice che funziona su qualsiasi grafo | ✅ | I tre punti assumono un `nx.Graph` semplice non orientato, senza cappi; [`leggi_edgelist`](progetto/src/grafi.py#L96) legge una rete da file |
| R2, prove su diverse classi di reti (nei video 3 e 4 si vede solo Barabási-Albert) | ✅ | [`grafo_regolare`](progetto/src/grafi.py#L63), [`grafo_erdos_renyi`](progetto/src/grafi.py#L75) e [`grafo_barabasi_albert`](progetto/src/grafi.py#L88); [`grafi_di_prova`](progetto/esperimenti.py#L45) li prepara per tutti gli esperimenti |
| R3, report | ✅ revisionato e allineato alla discussione EN+IT | [`documentazione/report/`](documentazione/report/) |
| R4, presentazione di 10 minuti | 🟡 nuova versione revisionata con traccia e numerazione; resta la prova cronometrata | [`documentazione/slide/`](documentazione/slide/) |

## Repository completo e consegna compatta

App Streamlit, test e `__init__.py` rimangono nel repository. La consegna li
esclude e usa cinque sole dipendenze operative. Il suo [README](documentazione/README_consegna.md)
spiega l’avvio da `esperimenti.py` con comandi Windows, Linux e macOS.
`python prepara_consegna.py` genera cartella e ZIP in `consegna/`; i file generati
non vengono versionati. Il conteggio qui sotto riguarda il repository completo.

## Quanto codice c'è

3.034 righe di Python in 12 file, di cui circa 1.740 di solo codice; il resto sono commenti, spiegazioni e righe vuote (conteggio del 29/12/2026).

| Parte | A che cosa serve | Righe totali | Righe di solo codice |
|---|---|---|---|
| [strategico.py](progetto/src/strategico.py) | punto 1 | 462 | 163 |
| [coalizionale.py](progetto/src/coalizionale.py) | punto 2 | 447 | 185 |
| [matching.py](progetto/src/matching.py) | punto 3 | 261 | 124 |
| [grafi.py](progetto/src/grafi.py) | costruire i grafi e controllare i set | 172 | 68 |
| **Il cuore del progetto (`src/`)** | **risolve la traccia** | **1.342** | **540** |
| [esperimenti.py](progetto/esperimenti.py) | prove, tabelle e figure | 593 | 426 |
| [app.py](progetto/app/app.py) | interfaccia Streamlit (extra) | 359 | 306 |
| [tests/](progetto/tests/) (5 file) | 254 test | 739 | 466 |
| `__init__.py` | file di servizio | 1 | 0 |
| **Totale** | | **3.034** | **1.738** |

## Quali PDF del prof servono per il progetto

Le lezioni e i laboratori in cui il prof spiega i concetti usati nel codice. Le pagine sono quelle del file PDF. I PDF del prof stanno solo sul PC (`lessons/` e `labs/` non sono nel repository), quindi i link funzionano solo lì.

| PDF del prof | Pagine | Che cosa spiega | Dove si usa |
|---|---|---|---|
| [Lesson 3, Non Cooperative Game Theory](lessons/Lesson_3_Non_Cooperative_Game_Theory.pdf) | 19-27 | best response, Pure Nash Equilibrium | **Punto 1** (video 1 e 2) |
| [Lab 03, Non Cooperative Game Theory](labs/03-non-cooperativi/Lab03-Non_Cooperative_Game_Theory.pdf) | 22-25 | potential game, Best Response Dynamics, un gioco in cui i nodi di un grafo sono i giocatori | **Punto 1** (video 2) |
| [Lesson 4, Non Cooperative Game Theory II](lessons/Lesson_4_Non_Cooperative_Game_Theory_II.pdf) | 73-84 | Fictitious Play e Regret Matching | **Punto 1** (video 3) |
| [Lesson 5, Coalitional Game Theory I](lessons/Lesson_5_Coalitional_Game_Theory_I.pdf) | 11-17 e 81-97 | characteristic function, Shapley value, additività | **Punto 2** (video 4) |
| [Lesson 6, Coalitional Game Theory II](lessons/Lesson_6_Coalitional_Game_Theory_II.pdf) | 24-34 e 78-86 | giochi su grafo con lo Shapley value in formula chiusa, Monte Carlo | **Punto 2** (video 4) |
| [Lesson 8, Matching Theory](lessons/Lesson_8_Matching_Theory.pdf) | 11-13 e 70-87 | assegnare oggetti con capacità, massimizzare una funzione globale, min-cost flow | **Punto 3** (video 5) |
| [Lab 08, Matching](labs/08-matching/Lab08-Matching.pdf) | 16-21 | impostare il min-cost flow in NetworkX | **Punto 3** (video 5) |
