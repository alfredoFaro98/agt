"""Punto 1 della traccia: il gioco strategico.

IL GIOCO
--------
- Giocatori: i nodi del grafo.
- Azioni: s_i = 1 ("entro nel security set", metto una guardia) oppure s_i = 0.
- Payoff, con due parametri 0 < c < alfa:

      u_i(s) = -c                                    se s_i = 1
      u_i(s) = -alfa * #{vicini j di i con s_j = 0}  se s_i = 0

  Entrare costa c (il prezzo della guardia). Chi resta fuori paga alfa per
  ogni arco che lascia scoperto, cioè per ogni vicino rimasto fuori anche lui.

PERCHÉ I PURE NASH EQUILIBRIA SONO I MINIMAL NETWORK SECURITY SET
-----------------------------------------------------------------
Se k è il numero di vicini di i che giocano 0, i confronta -c (entrare) con
-alfa*k (restare fuori):
    - k >= 1: -alfa*k <= -alfa < -c, quindi entra (best response 1);
    - k  = 0: 0 > -c, quindi resta fuori (best response 0).
La best response è sempre unica (nessun pareggio), perché 0 < c < alfa.

(=>) Sia s un PNE e S = {i : s_i = 1}.
     Ogni nodo fuori da S ha tutti i vicini in S (altrimenti entrerebbe),
     quindi nessun arco ha entrambi gli estremi fuori: S è un security set.
     Ogni nodo in S ha almeno un vicino fuori (altrimenti uscirebbe), quindi
     non è superfluo: S è minimale.
(<=) Sia S un minimal security set. Un nodo fuori da S ha tutti i vicini in
     S (S copre i suoi archi), quindi la sua best response è 0. Un nodo in S
     non è superfluo, quindi ha almeno un vicino fuori e la sua best response
     è 1. Nessuno vuole cambiare: è un PNE.

PERCHÉ UN PNE ESISTE SEMPRE: È UN POTENTIAL GAME
------------------------------------------------
    Phi(s) = -c * sum_i s_i  -  alfa * #{archi (i, j) con s_i = s_j = 0}
Quando un solo giocatore cambia azione, la variazione del suo payoff è
esattamente la variazione di Phi (exact potential game, Monderer-Shapley).
Il massimo di Phi su un insieme finito di profili è quindi un PNE. Ogni
mossa di best response fa crescere Phi di almeno min(c, alfa - c) > 0, e
per questo la Best Response Dynamics termina sempre.

I TRE ALGORITMI
---------------
Tutti restituiscono un `Risultato`: il profilo finale, la storia (l'insieme
dei nodi a 1 dopo ogni iterazione, storia[0] = profilo iniziale), il numero
di iterazioni e il flag `convergenza`. Il flag è True solo quando l'algoritmo
è entrato in uno stato da cui non può più uscire, e quello stato è un PNE
(il criterio esatto è spiegato in ogni funzione).

- best_response_dynamics: a ogni giro i nodi, in ordine casuale, passano uno
  alla volta alla propria best response.
- fictitious_play: ogni nodo risponde alla frequenza con cui i vicini hanno
  giocato 1 finora (con inerzia, vedi la funzione).
- regret_matching: ogni nodo cambia azione con probabilità proporzionale al
  rimpianto accumulato per non averlo fatto (Hart e Mas-Colell, 2000).
"""
from __future__ import annotations

import random
from collections.abc import Hashable, Iterable
from dataclasses import dataclass, field
from itertools import product

import networkx as nx
from src.grafi import controlla_grafo
Nodo = Hashable
Profilo = dict  # nodo -> 0/1

# Valori predefiniti dei parametri del payoff: basta che sia 0 < C < ALFA.
C = 0.5
ALFA = 1.0


# ---------------------------------------------------------------------------
# Risultato comune ai tre algoritmi
# ---------------------------------------------------------------------------

# È la scheda che ogni algoritmo restituisce quando ha finito: com'è andata e chi ha la guardia.
# NON fa calcoli sul gioco e non contiene il grafo: conserva soltanto il risultato.
# Esempio: r = best_response_dynamics(G); r.insieme sono i nodi con la guardia.
@dataclass
class Risultato:
    """Output di un algoritmo iterativo.

    profilo     profilo finale (nodo -> 0/1)
    storia      insieme dei nodi che giocano 1 dopo ogni iterazione;
                storia[0] è il profilo iniziale (come "Iteration 0" nella traccia)
    convergenza True se l'algoritmo si è fermato in un PNE da cui non esce più
    algoritmo   nome dell'algoritmo, per tabelle e figure
    extra       dati propri dell'algoritmo (credenze finali, rimpianti, ...)
    """
    profilo: Profilo
    storia: list[frozenset]
    convergenza: bool
    algoritmo: str
    extra: dict = field(default_factory=dict)

    # È una proprietà che dice quante iterazioni ha fatto l'algoritmo.
    # NON conta la situazione di partenza, che è la prima foto della storia: per questo c'è il -1.
    @property
    def iterazioni(self) -> int:
        """Numero di iterazioni eseguite (la storia contiene anche lo stato iniziale)."""
        return len(self.storia) - 1

    # È una proprietà che dà i nodi che alla fine hanno la guardia: è la risposta al punto 1.
    # NON restituisce il grafo, solo i nomi dei nodi. Si scrive r.insieme, senza parentesi.
    @property
    def insieme(self) -> frozenset:
        """I nodi che nel profilo finale giocano 1: il security set trovato."""
        return insieme_da_profilo(self.profilo)


# ---------------------------------------------------------------------------
# Profili
# ---------------------------------------------------------------------------

# È una funzione che riceve la rete e l'elenco di chi ha la guardia, e scrive accanto a ogni
# nodo 1 se ce l'ha, 0 se non ce l'ha.
# NON decide chi deve avere la guardia (glielo dice chi la chiama) e non controlla gli archi.
# Esempio: "solo il nodo 3" diventa "nodo 3: 1, tutti gli altri: 0".
def profilo_da_insieme(G: nx.Graph, S: Iterable[Nodo]) -> Profilo:
    """Il profilo in cui giocano 1 esattamente i nodi di S."""
    S = set(S)
    return {i: int(i in S) for i in G.nodes}


# È una funzione che fa il contrario: riceve le scelte di tutti e restituisce solo i nodi
# che hanno la guardia.
# NON cambia le scelte di nessuno e non dice se sono buone: le legge soltanto.
# Esempio: "nodo 3: 1, tutti gli altri: 0" diventa "solo il nodo 3".
def insieme_da_profilo(s: Profilo) -> frozenset:
    """L'insieme dei nodi che giocano 1 nel profilo s."""
    return frozenset(i for i, a in s.items() if a == 1)


# È una funzione che prepara la situazione di partenza, prima che l'algoritmo cominci.
# Se non le si dice niente mette tutti fuori (0). Se riceve un insieme di nodi lo traduce in
# profilo. Se riceve un profilo già pronto controlla che sia scritto bene (tutti i nodi,
# ognuno con 0 o 1) e ne fa una copia.
# NON fa giocare nessuno e non cerca l'equilibrio: quello lo fa l'algoritmo, dopo.
def _profilo_iniziale(G: nx.Graph, s0) -> Profilo:
    """Normalizza il profilo iniziale passato agli algoritmi.

    None              -> tutti a 0 (come la figura della traccia: Iteration 0 tutta bianca)
    dict nodo -> 0/1  -> copiato, dopo aver controllato che copra tutti i nodi
    altro iterabile   -> interpretato come l'insieme dei nodi che giocano 1
    """
    if s0 is None:
        return {i: 0 for i in G.nodes}
    if isinstance(s0, dict):
        if set(s0) != set(G.nodes):
            raise ValueError("il profilo iniziale deve assegnare un'azione a ogni nodo del grafo")
        if any(a not in (0, 1) for a in s0.values()):
            raise ValueError("le azioni ammesse sono solo 0 e 1")
        return dict(s0)
    return profilo_da_insieme(G, s0)


# È una funzione che controlla i due costi: la guardia (c) deve costare più di zero e meno
# della multa (alfa). Se non è così ferma il programma con un messaggio di errore.
# NON sceglie i costi, non li corregge e non restituisce niente: se vanno bene si prosegue.
# Esempio: c=0.5 e alfa=1 vanno bene; c=1.5 e alfa=1 danno errore.
def _controlla_parametri(c: float, alfa: float) -> None:
    """Il gioco funziona solo con 0 < c < alfa (vedi la docstring del modulo)."""
    if not 0 < c < alfa:
        raise ValueError(f"serve 0 < c < alfa, ricevuti c={c}, alfa={alfa}: "
                         "altrimenti i PNE non sono più i minimal security set")


# ---------------------------------------------------------------------------
# Il gioco: payoff, best response, equilibri, potenziale
# ---------------------------------------------------------------------------

# È una funzione che conta quanti vicini del nodo i sono fuori (giocano 0).
# NON guarda se i stesso è dentro o fuori, e non guarda i nodi che non sono suoi vicini.
# Esempio: i ha due vicini, uno dentro e uno fuori: risponde 1.
def _vicini_a_zero(G: nx.Graph, s: Profilo, i: Nodo) -> int:
    """Quanti vicini di i giocano 0: gli archi che i lascerebbe scoperti stando fuori."""
    return sum(1 for j in G.neighbors(i) if s[j] == 0)


# È una funzione che risponde a "quanto otterrebbe i se facesse a?". Se entra (a = 1) paga la
# guardia; se resta fuori (a = 0) paga una multa per ogni vicino che è fuori anche lui.
# I numeri sono negativi perché sono costi: più vicino a zero vuol dire meglio.
# NON cambia la scelta di i: è solo una prova, gli altri restano fermi.
# Esempio: con un vicino fuori, entrare dà -0.5 e restare fuori dà -1.
def payoff_azione(G: nx.Graph, s: Profilo, i: Nodo, a: int,
                  c: float = C, alfa: float = ALFA) -> float:
    """Payoff che il nodo i otterrebbe giocando a, lasciando fermi gli altri."""
    if a == 1:
        return -c
    return -alfa * _vicini_a_zero(G, s, i)


# È una funzione che dice quanto ottiene i adesso, con la scelta che sta già facendo.
# NON prova l'altra scelta. Gli algoritmi non la chiamano: serve ai test.
def payoff(G: nx.Graph, s: Profilo, i: Nodo, c: float = C, alfa: float = ALFA) -> float:
    """Payoff del nodo i nel profilo s (dict nodo -> 0/1)."""
    return payoff_azione(G, s, i, s[i], c, alfa)


# È una funzione che dice qual è la mossa che conviene a i, se gli altri restano fermi:
# 1 = entrare, 0 = restare fuori. Confronta i due payoff e sceglie il più grande.
# NON fa la mossa: la suggerisce soltanto, poi è l'algoritmo che cambia il profilo.
# Esempio: un vicino è fuori, risponde 1; tutti i vicini sono dentro, risponde 0.
def best_response(G: nx.Graph, s: Profilo, i: Nodo, c: float = C, alfa: float = ALFA) -> int:
    """Azione migliore di i, dato il resto del profilo.

    Con 0 < c < alfa si riduce alla regola: entro (1) se almeno un vicino è
    fuori, altrimenti resto fuori (0). Il calcolo passa comunque dai payoff,
    così la funzione resta corretta anche se un giorno il payoff cambia.
    """
    _controlla_parametri(c, alfa)
    return int(payoff_azione(G, s, i, 1, c, alfa) > payoff_azione(G, s, i, 0, c, alfa))


# È una funzione che controlla se la situazione è un equilibrio (PNE): ogni nodo sta già
# facendo la mossa che gli conviene? Risponde True o False.
# NON cerca l'equilibrio e non cambia niente: controlla il profilo che riceve.
def is_pure_nash(G: nx.Graph, s: Profilo, c: float = C, alfa: float = ALFA) -> bool:
    """Nessun nodo migliora cambiando azione da solo."""
    return all(s[i] == best_response(G, s, i, c, alfa) for i in G.nodes)


# È una funzione che dà un punteggio unico a tutta la rete: toglie c per ogni guardia e alfa per
# ogni arco scoperto. Quando un nodo cambia mossa, sale o scende quanto il payoff di quel nodo.
# NON è la somma dei payoff (ogni arco scoperto conta una volta sola, non due).
# Gli algoritmi non la chiamano: serve ai test, per verificare la teoria.
def potenziale(G: nx.Graph, s: Profilo, c: float = C, alfa: float = ALFA) -> float:
    """Funzione potenziale Phi: cresce esattamente quanto il payoff di chi cambia azione."""
    guardie = sum(s.values())
    scoperti = sum(1 for u, v in G.edges if s[u] == 0 and s[v] == 0)
    return -c * guardie - alfa * scoperti


# È una funzione che prova tutte le combinazioni possibili di 0 e 1 e tiene gli equilibri.
# NON va bene per reti grandi: con n nodi le combinazioni sono 2^n. Gli algoritmi non la
# chiamano: serve ai test, per controllare che i PNE siano proprio i minimal security set.
def tutti_i_pne(G: nx.Graph, c: float = C, alfa: float = ALFA) -> list[frozenset]:
    """Tutti i PNE per forza bruta (2^n profili): solo per grafi piccoli.

    Serve ai test e agli esperimenti per verificare che PNE e minimal
    security set coincidano e per sapere quanti equilibri ci sono.
    """
    nodi = list(G.nodes)
    if len(nodi) > 22:
        raise ValueError("forza bruta su più di 22 nodi: troppi profili (2^n)")
    equilibri = []
    for azioni in product((0, 1), repeat=len(nodi)):
        s = dict(zip(nodi, azioni))
        if is_pure_nash(G, s, c, alfa):
            equilibri.append(insieme_da_profilo(s))
    return equilibri


# ---------------------------------------------------------------------------
# Algoritmo 1: Best Response Dynamics
# ---------------------------------------------------------------------------

# È l'algoritmo che fa muovere i nodi uno alla volta: ognuno guarda i vicini ADESSO e passa
# alla mossa che gli conviene. Quando in un giro intero nessuno cambia, è un equilibrio.
# NON ha memoria del passato e non cerca l'insieme più piccolo: ne trova uno minimale, cioè
# senza guardie di troppo. Il caso c'è solo nell'ordine dei nodi, non nelle decisioni.
def best_response_dynamics(G: nx.Graph, s0=None, seed: int | None = None,
                           c: float = C, alfa: float = ALFA,
                           max_iterazioni: int = 10_000,
                           ordine_casuale: bool = True) -> Risultato:
    """Best Response Dynamics asincrona (un nodo alla volta).

    Un'iterazione è un giro completo sui nodi, come nella figura della
    traccia: ogni nodo, al suo turno, passa alla best response rispetto al
    profilo corrente (che include le mosse già fatte nello stesso giro).
    L'ordine dei nodi è rimescolato a ogni giro con il seed dato; con
    ordine_casuale=False si usa sempre l'ordine di G.nodes.

    Arresto: un giro senza cambiamenti. In quel momento ogni nodo gioca già
    la propria best response, quindi il profilo è un PNE. Il gioco è un
    potential game, quindi l'arresto arriva sempre entro un numero finito di
    giri; max_iterazioni è solo una protezione.
    """
    _controlla_parametri(c, alfa)
    rng = random.Random(seed)
    s = _profilo_iniziale(controlla_grafo(G), s0)
    storia = [insieme_da_profilo(s)]
    nodi = list(G.nodes)
    mosse = 0  # numero totale di cambi di azione, utile nei confronti

    convergenza = False
    for _ in range(max_iterazioni):
        if ordine_casuale:
            rng.shuffle(nodi)
        cambiato = False
        for i in nodi:
            br = best_response(G, s, i, c, alfa)
            if br != s[i]:
                s[i] = br
                cambiato = True
                mosse += 1
        if not cambiato:
            # Giro a vuoto: è un PNE. Non lo aggiungiamo alla storia, perché
            # è identico all'ultimo profilo (la figura della traccia si ferma
            # a "Iteration 2" per lo stesso motivo).
            convergenza = True
            break
        storia.append(insieme_da_profilo(s))

    return Risultato(s, storia, convergenza, "Best Response Dynamics", {"mosse": mosse})


# ---------------------------------------------------------------------------
# Algoritmo 2: Fictitious Play (con inerzia)
# ---------------------------------------------------------------------------

# È l'algoritmo in cui ogni nodo guarda le ABITUDINI: conta quante volte ogni vicino è entrato
# finora e si aspetta che continui con la stessa frequenza. Poi decidono tutti insieme.
# NON guarda solo la situazione di adesso, come fa la BRD. Con probabilità `inerzia` un nodo
# ripete la mossa di prima: senza, potrebbero entrare e uscire tutti insieme per sempre.
def fictitious_play(G: nx.Graph, iterazioni: int = 10_000, seed: int | None = None,
                    s0=None, inerzia: float = 0.5,
                    c: float = C, alfa: float = ALFA) -> Risultato:
    """Fictitious Play simultaneo con inerzia.

    Credenze: ogni nodo i stima la probabilità che un vicino j giochi 1 con
    la frequenza empirica q_j (la frazione di turni passati in cui j ha
    giocato 1). Il payoff è lineare nelle azioni dei vicini, quindi il payoff
    atteso di restare fuori è semplicemente
        -alfa * sum_{j vicino di i} (1 - q_j)
    e la best response alle credenze è: entro se questa perdita attesa supera
    c, esco se è minore, e in caso di pareggio tengo l'azione attuale.

    Inerzia: a ogni turno ogni nodo, con probabilità `inerzia`, ripete
    l'azione precedente invece di aggiornarla. Senza inerzia tutti i nodi si
    muovono insieme e su molti grafi (per esempio quelli regolari) entrano ed
    escono tutti nello stesso momento senza fermarsi mai (abbiamo provato: 10
    convergenze su 70 prove). Con l'inerzia la simmetria si rompe. È la
    variante di Marden, Arslan e Shamma (2009), di cui è dimostrata la
    convergenza a un equilibrio puro nei potential game.

    Arresto esatto: il profilo corrente s è un PNE e ogni nodo, rispetto alle
    credenze aggiornate, sceglierebbe comunque s_i (in senso stretto). Da qui
    in poi tutti continuano a giocare s. Le nuove credenze sono una media tra
    le vecchie e s, e la perdita attesa di chi sta fuori resta sotto c (tende
    a 0), mentre quella di chi sta dentro resta sopra c (tende a
    alfa*k >= alfa > c). Lo stato non cambia più.
    """
    _controlla_parametri(c, alfa)
    if not 0 <= inerzia < 1:
        raise ValueError("l'inerzia è una probabilità in [0, 1)")
    rng = random.Random(seed)
    s = _profilo_iniziale(controlla_grafo(G), s0)
    storia = [insieme_da_profilo(s)]
    # quante volte ogni nodo ha giocato 1, contando anche il profilo iniziale
    volte_uno = {i: s[i] for i in G.nodes}
    turni = 1

    # È una funzione che dice quanta multa si aspetta di pagare i se resta fuori, in base alle
    # abitudini dei vicini. NON è la multa vera di adesso: è una previsione.
    def perdita_attesa_fuori(i) -> float:
        """Perdita attesa di i se resta fuori, secondo le credenze attuali."""
        return alfa * sum(1 - volte_uno[j] / turni for j in G.neighbors(i))

    # È una funzione che dice che cosa conviene a i secondo le abitudini dei vicini: entrare (1)
    # se la multa attesa supera il costo della guardia, altrimenti restare fuori (0).
    # NON fa la mossa: la suggerisce soltanto.
    def risposta_alle_credenze(i, attuale) -> int:
        perdita = perdita_attesa_fuori(i)
        if perdita > c:
            return 1
        if perdita < c:
            return 0
        return attuale  # pareggio: non cambio

    # È una funzione che dice se ci si può fermare per sempre: è un PNE e anche le abitudini
    # confermano a ogni nodo la sua mossa. NON basta il PNE: il passato potrebbe far uscire qualcuno.
    def assorbente() -> bool:
        """Il criterio d'arresto esatto descritto sopra."""
        if not is_pure_nash(G, s, c, alfa):
            return False
        for i in G.nodes:
            perdita = perdita_attesa_fuori(i)
            if (s[i] == 1 and not perdita > c) or (s[i] == 0 and not perdita < c):
                return False
        return True

    convergenza = assorbente()
    while not convergenza and turni <= iterazioni:
        # tutti decidono insieme, guardando le credenze del turno precedente
        s = {i: (s[i] if rng.random() < inerzia else risposta_alle_credenze(i, s[i]))
             for i in G.nodes}
        for i in G.nodes:          # il nuovo profilo entra nelle frequenze empiriche
            volte_uno[i] += s[i]
        turni += 1
        storia.append(insieme_da_profilo(s))
        convergenza = assorbente()

    credenze = {i: volte_uno[i] / turni for i in G.nodes}
    return Risultato(s, storia, convergenza, "Fictitious Play", {"credenze": credenze})


# ---------------------------------------------------------------------------
# Algoritmo 3: Regret Matching
# ---------------------------------------------------------------------------

# È l'algoritmo in cui ogni nodo segue il RIMPIANTO: dopo ogni turno somma quanto avrebbe
# guadagnato con l'altra mossa. Più rimpianto ha, più è probabile che cambi.
# NON fa cambiare di sicuro chi ha rimpianto: è una probabilità, al massimo 1/2.
# Anche qui si muovono tutti insieme, e di solito servono più turni che con gli altri due.
def regret_matching(G: nx.Graph, iterazioni: int = 10_000, seed: int | None = None,
                    s0=None, mu: float | None = None,
                    c: float = C, alfa: float = ALFA) -> Risultato:
    """Regret Matching di Hart e Mas-Colell (2000).

    Con due azioni, il rimpianto D_i[k] di un nodo i per l'azione k è la
    somma, sui turni in cui i ha giocato k, di quanto avrebbe guadagnato
    giocando l'altra azione:
        D_i[k] += u_i(1 - k, s_-i) - u_i(k, s_-i)
    Al turno t, chi sta giocando k passa all'altra azione con probabilità
        max(D_i[k], 0) / (mu * t)
    e altrimenti ripete k. La costante mu fa da inerzia: deve essere più
    grande della massima differenza di payoff possibile. Di default
    mu = 2 * (alfa * grado_massimo + c), così la probabilità di cambiare non
    supera mai 1/2.

    Hart e Mas-Colell garantiscono che la distribuzione empirica converge
    agli equilibri correlati. Qui ci interessa un equilibrio puro, quindi
    usiamo un arresto esatto: il profilo s è un PNE e nessun nodo ha
    rimpianto positivo per l'azione che sta giocando. Da qui nessuno cambia
    più: in un PNE (stretto) ogni turno aggiunge a D_i[s_i] una quantità
    negativa, e i rimpianti possono solo scendere.
    """
    _controlla_parametri(c, alfa)
    rng = random.Random(seed)
    s = _profilo_iniziale(controlla_grafo(G), s0)
    storia = [insieme_da_profilo(s)]
    if mu is None:
        grado_max = max((d for _, d in G.degree), default=0)
        mu = 2 * (alfa * grado_max + c)
    rimpianto = {i: [0.0, 0.0] for i in G.nodes}  # rimpianto[i][k] = D_i[k]

    # È una funzione che dice se ci si può fermare per sempre: è un PNE e nessuno rimpiange la
    # mossa che sta facendo. NON basta il PNE: un vecchio rimpianto potrebbe far cambiare un nodo.
    def assorbente() -> bool:
        return (is_pure_nash(G, s, c, alfa)
                and all(rimpianto[i][s[i]] <= 0 for i in G.nodes))

    convergenza = False
    for t in range(1, iterazioni + 1):
        # 1) aggiorno i rimpianti con il profilo appena giocato
        for i in G.nodes:
            k = s[i]
            rimpianto[i][k] += (payoff_azione(G, s, i, 1 - k, c, alfa)
                                - payoff_azione(G, s, i, k, c, alfa))
        if assorbente():
            convergenza = True
            break
        # 2) ognuno decide se cambiare, in proporzione al rimpianto positivo
        s = {i: (1 - s[i] if rng.random() < max(rimpianto[i][s[i]], 0) / (mu * t) else s[i])
             for i in G.nodes}
        storia.append(insieme_da_profilo(s))

    return Risultato(s, storia, convergenza, "Regret Matching",
                     {"rimpianti": rimpianto, "mu": mu})
