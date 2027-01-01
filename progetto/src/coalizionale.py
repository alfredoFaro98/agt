"""Punto 2 della traccia: il gioco coalizionale.

IL GIOCO
--------
Giocatori: i nodi. Una coalizione C è un insieme di nodi. La characteristic
function v(C) deve dire se C è un network security set (NSS) o quanto ne è
lontana. Ne esploriamo tre, come chiede la traccia:

1. v_copertura(C) = 1 se C è un NSS, 0 altrimenti.
   È un simple game: dice solo "sì o no". Lo Shapley value di i è la
   probabilità che i, arrivando in un ordine casuale, sia proprio il nodo
   che completa la copertura (il nodo "pivotale"). Non abbiamo una formula
   chiusa: si calcola esattamente su tutte le 2^n coalizioni (grafi piccoli)
   oppure si stima con Monte Carlo.

2. v_archi(C) = numero di archi con almeno un estremo in C.
   Misura quanto C è lontana da un NSS: |E| - v_archi(C) è il numero di archi
   scoperti, e C è un NSS se e solo se v_archi(C) = |E|.

3. v_protetti(C) = numero di nodi protetti, cioè di nodi j che sono in C
   oppure hanno tutti i vicini in C. È la definizione della traccia, nodo per
   nodo: C è un NSS se e solo se tutti i nodi sono protetti.

L'ADDITIVITÀ DELLO SHAPLEY VALUE (il suggerimento della traccia)
----------------------------------------------------------------
Se v = v_1 + v_2, allora phi(v) = phi(v_1) + phi(v_2). v_archi e v_protetti
sono somme di giochi piccolissimi, e per questo hanno una formula chiusa
esatta su grafi di qualsiasi dimensione:

- v_archi = somma sugli archi e = (u, w) di v_e(C) = [u in C oppure w in C].
  Nel gioco v_e contano solo u e w, e chi arriva per primo copre l'arco:
  ciascuno riceve 1/2. Sommando sugli archi:   phi_i = grado(i) / 2.

- v_protetti = somma sui nodi j di v_j(C) = [j in C oppure N(j) dentro C].
  Nel gioco v_j contano j e i suoi d = grado(j) vicini, in un ordine casuale
  di questi d+1 giocatori. Il valore passa a 1 appena arriva j, oppure appena
  arriva l'ultimo vicino, se j non è ancora arrivato:
      j è pivotale se non è l'ultimo dei d+1:          probabilità d/(d+1)
      un vicino è pivotale se j è l'ultimo e lui è
      l'ultimo dei vicini:                              probabilità 1/(d(d+1))
  (somma: d/(d+1) + d * 1/(d(d+1)) = 1). Un nodo isolato è sempre protetto e
  non dà niente a nessuno. Sommando sui nodi:
      phi_i = d_i/(d_i+1) + somma_{j vicino di i} 1/(d_j (d_j+1))

Le formule chiuse sono verificate nei test contro il calcolo esatto e contro
la definizione (tutte le permutazioni). La funzione `somma` costruisce
combinazioni lineari di characteristic function, e lo Shapley value della
combinazione è la combinazione degli Shapley value.

DALLO SHAPLEY VALUE A UN MINIMAL NSS
------------------------------------
minimal_set_da_shapley: si aggiungono i nodi in ordine di Shapley value
decrescente, saltando quelli che non coprono archi nuovi, finché C è un NSS.
Poi si tolgono i nodi superflui in ordine di Shapley value crescente. Il
risultato è sempre un minimal NSS, e per il punto 1 è quindi anche un Pure
Nash Equilibrium: l'approccio coalizionale sceglie uno degli equilibri.
"""
from __future__ import annotations

import math
import random
from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass

import networkx as nx
import numpy as np
from src.grafi import controlla_grafo
Nodo = Hashable

# Oltre questa soglia il calcolo esatto su 2^n coalizioni diventa troppo pesante.
MAX_NODI_ESATTO = 22


# ---------------------------------------------------------------------------
# Characteristic function: un valore v(C) e tre modi di calcolarlo
# ---------------------------------------------------------------------------

# È la scheda di una characteristic function: contiene la regola che dà un voto a un gruppo di
# nodi (valore) e, se ci sono, tre scorciatoie per fare i conti più in fretta.
# NON contiene il grafo e non calcola lo Shapley value da sola: lo fanno le funzioni shapley_*.
# Esempio: V_ARCHI(G, {3}) dice quanti archi copre il gruppo formato dal solo nodo 3.
@dataclass(frozen=True)
class FunzioneCaratteristica:
    """Una characteristic function v(C) sul grafo.

    valore      v(G, C) per una coalizione C (insieme di nodi): la definizione,
                semplice e lenta. È il riferimento nei test.
    marginali   (facoltativo) dato un ordine dei nodi, restituisce il contributo
                marginale di ciascun nodo, v(prima di i + i) - v(prima di i),
                in tempo O(n + m). Serve al Monte Carlo.
    su_maschere (facoltativo) v calcolata in blocco su un array numpy di
                maschere di bit (bit k = k-esimo nodo). Serve al calcolo esatto
                su tutte le 2^n coalizioni.
    formula     (facoltativo) lo Shapley value esatto in forma chiusa, se esiste.
    Se un campo facoltativo manca, gli algoritmi ripiegano su `valore`: così
    funziona qualsiasi characteristic function, anche definita al momento.
    """
    nome: str
    valore: Callable[[nx.Graph, frozenset], float]
    marginali: Callable[[nx.Graph, list], dict] | None = None
    su_maschere: Callable[[nx.Graph, list, np.ndarray], np.ndarray] | None = None
    formula: Callable[[nx.Graph], dict] | None = None

    # È il metodo che permette di usare la scheda come una funzione: V_ARCHI(G, C).
    # NON aggiunge calcoli: trasforma C in un insieme e chiama valore.
    def __call__(self, G: nx.Graph, C: Iterable[Nodo]) -> float:
        return self.valore(G, frozenset(C))


# --- 1. v_copertura: simple game -------------------------------------------

# È una funzione che risponde "sì o no": il gruppo C copre tutti gli archi? Sì = 1, no = 0.
# NON dice quanto manca: con un solo arco scoperto o con dieci risponde sempre 0.
# Esempio: rete A - B - C. Il gruppo {B} vale 1, il gruppo {A} vale 0.
def _copertura_valore(G, C):
    return float(all(u in C or w in C for u, w in G.edges))


# È una funzione che fa arrivare i nodi uno alla volta, nell'ordine dato, e dà 1 punto a chi
# copre l'ultimo arco scoperto (il nodo "pivotale"). Tutti gli altri prendono 0.
# NON sceglie l'ordine e non fa la media: guarda un ordine solo.
# Esempio: rete A - B - C, ordine A, C, B: il punto va a C, perché con A e C è tutto coperto.
def _copertura_marginali(G, ordine):
    """Lungo l'ordine si tiene il numero di archi ancora scoperti: il nodo che
    lo porta a zero è l'unico con contributo 1."""
    dentro = set()
    scoperti = G.number_of_edges()
    contributi = {}
    for i in ordine:
        nuovi = sum(1 for j in G.neighbors(i) if j not in dentro)  # archi che i copre ora
        prima = scoperti
        scoperti -= nuovi
        contributi[i] = 1.0 if prima > 0 and scoperti == 0 else 0.0
        dentro.add(i)
    return contributi


# È una funzione che conta gli archi coperti da TANTI gruppi in una volta sola. Ogni gruppo è
# scritto come un numero (maschera): il bit k vale 1 se il k-esimo nodo è nel gruppo.
# NON è una regola nuova: dà gli stessi numeri di _archi_valore, ma molto più in fretta.
# Esempio: rete A - B - C. La maschera 5 è 101 in binario, cioè il gruppo {A, C}: 2 archi coperti.
def _archi_coperti_maschere(G, nodi, maschere):
    indice = {v: k for k, v in enumerate(nodi)}
    coperti = np.zeros(len(maschere), dtype=np.int64)
    for u, w in G.edges:
        coperti += ((maschere >> indice[u]) | (maschere >> indice[w])) & 1
    return coperti


# È una funzione che fa la domanda "sì o no" di _copertura_valore a tanti gruppi insieme:
# 1 dove gli archi coperti sono tutti, 0 altrove.
def _copertura_maschere(G, nodi, maschere):
    return (_archi_coperti_maschere(G, nodi, maschere) == G.number_of_edges()).astype(float)


# È la prima scheda pronta. L'ultimo campo è None: per questa funzione non abbiamo una formula.
V_COPERTURA = FunzioneCaratteristica(
    "v_copertura", _copertura_valore, _copertura_marginali, _copertura_maschere, None)


# --- 2. v_archi: archi coperti ----------------------------------------------

# È una funzione che conta gli archi coperti dal gruppo C (almeno un estremo in C).
# NON dice solo sì o no: gli archi totali meno questo numero dicono quanto manca.
# Esempio: rete A - B - C. Il gruppo {A} vale 1, il gruppo {B} vale 2.
def _archi_valore(G, C):
    return float(sum(1 for u, w in G.edges if u in C or w in C))


# È una funzione che fa arrivare i nodi nell'ordine dato e segna quanti archi nuovi copre
# ognuno: quelli verso i vicini che non sono ancora arrivati.
# NON conta gli archi già coperti da un vicino arrivato prima.
# Esempio: rete A - B - C, ordine A, B, C: A ne copre 1, B ne copre 1, C nessuno.
def _archi_marginali(G, ordine):
    """Il contributo di i sono gli archi verso vicini non ancora arrivati."""
    dentro = set()
    contributi = {}
    for i in ordine:
        contributi[i] = float(sum(1 for j in G.neighbors(i) if j not in dentro))
        dentro.add(i)
    return contributi


# È una funzione che dà _archi_valore per tanti gruppi insieme: il conto lo ha già fatto
# _archi_coperti_maschere, qui i numeri diventano solo decimali (float).
def _archi_maschere(G, nodi, maschere):
    return _archi_coperti_maschere(G, nodi, maschere).astype(float)


# È la formula veloce: lo Shapley value di un nodo è la metà del suo numero di vicini.
# NON prova né gruppi né ordini: per questo va bene su reti di qualsiasi dimensione.
# Esempio: rete A - B - C: A vale 0.5, B vale 1, C vale 0.5.
def _archi_formula(G):
    """Additività: ogni arco dà 1/2 a ciascun estremo, quindi phi_i = grado / 2."""
    return {i: G.degree(i) / 2 for i in G.nodes}


# È la seconda scheda pronta: ha tutte e tre le scorciatoie, anche la formula.
V_ARCHI = FunzioneCaratteristica(
    "v_archi", _archi_valore, _archi_marginali, _archi_maschere, _archi_formula)


# --- 3. v_protetti: nodi protetti (definizione della traccia) -----------------

# È una funzione che conta i nodi protetti dal gruppo C: quelli che sono in C, oppure che
# hanno tutti i vicini in C.
# NON conta gli archi: qui il punto è per i nodi. Un nodo senza vicini è sempre protetto.
# Esempio: rete A - B - C. Il gruppo {A} vale 1, il gruppo {B} vale 3 (protegge anche A e C).
def _protetti_valore(G, C):
    return float(sum(1 for j in G.nodes if j in C or all(k in C for k in G.neighbors(j))))


# È una funzione che fa arrivare i nodi nell'ordine dato e segna quanti nodi in più sono
# protetti grazie a ognuno: se stesso, e i vicini a cui mancava solo lui.
# NON dà punti per un nodo che era già protetto.
# Esempio: rete A - B - C, ordine A, B, C: A prende 1 (se stesso), B prende 2 (se stesso e C), C prende 0.
def _protetti_marginali(G, ordine):
    """mancanti[j] = vicini di j non ancora arrivati. Quando arriva i:
    - i diventa protetto, se non lo era già (cioè se gli mancavano vicini);
    - un vicino j non ancora arrivato diventa protetto se i era il suo
      ultimo vicino mancante (mancanti[j] passa da 1 a 0)."""
    mancanti = {j: G.degree(j) for j in G.nodes}
    dentro = set()
    contributi = {}
    for i in ordine:
        guadagno = 1 if mancanti[i] > 0 else 0
        for j in G.neighbors(i):
            mancanti[j] -= 1
            if j not in dentro and mancanti[j] == 0:
                guadagno += 1
        contributi[i] = float(guadagno)
        dentro.add(i)
    return contributi


# È una funzione che dà _protetti_valore per tanti gruppi insieme, usando le maschere.
# Anche i vicini di un nodo diventano una maschera: così "tutti i vicini sono nel gruppo?" è un solo confronto.
def _protetti_maschere(G, nodi, maschere):
    indice = {v: k for k, v in enumerate(nodi)}
    protetti = np.zeros(len(maschere), dtype=np.int64)
    for j in nodi:
        vicini = 0
        for k in G.neighbors(j):
            vicini |= 1 << indice[k]
        dentro = (maschere >> indice[j]) & 1
        tutti_i_vicini = (maschere & vicini) == vicini
        protetti += dentro | tutti_i_vicini
    return protetti.astype(float)


# È la formula veloce per i nodi protetti: ogni nodo j mette in palio 1 punto e lo divide tra
# sé, d/(d+1), e i suoi d vicini, 1/(d(d+1)) a testa.
# NON prova né gruppi né ordini. Un nodo senza vicini non mette in palio niente.
# Esempio: rete A - B - C: A vale 2/3, B vale 5/3, C vale 2/3 (in tutto 3, i nodi della rete).
def _protetti_formula(G):
    """Additività: somma dei giochi v_j di ogni nodo (vedi la docstring del modulo)."""
    phi = {i: 0.0 for i in G.nodes}
    for j in G.nodes:
        d = G.degree(j)
        if d == 0:
            continue  # nodo isolato: sempre protetto, nessuno è pivotale
        phi[j] += d / (d + 1)
        for k in G.neighbors(j):
            phi[k] += 1 / (d * (d + 1))
    return phi


# È la terza scheda pronta, anche questa con tutte le scorciatoie.
V_PROTETTI = FunzioneCaratteristica(
    "v_protetti", _protetti_valore, _protetti_marginali, _protetti_maschere, _protetti_formula)

# È l'elenco delle tre schede, da cercare per nome: FUNZIONI["v_archi"]. Lo usano app ed esperimenti.
FUNZIONI = {f.nome: f for f in (V_COPERTURA, V_ARCHI, V_PROTETTI)}


# --- combinazioni lineari: l'additività in pratica --------------------------

# È una funzione che crea una scheda nuova mescolando quelle che riceve, ognuna con il suo peso.
# NON calcola lo Shapley value e non modifica le schede di partenza. Una scorciatoia c'è nella
# scheda nuova solo se ce l'hanno tutte quelle mescolate.
# Esempio: somma([V_ARCHI, V_PROTETTI], [1, 2]) dà il voto "archi coperti + 2 volte i nodi protetti".
def somma(funzioni: list[FunzioneCaratteristica], pesi: list[float] | None = None,
          nome: str | None = None) -> FunzioneCaratteristica:
    """La characteristic function  v = somma_k pesi[k] * funzioni[k].

    Tutto è lineare: valori, contributi marginali, formule. Lo Shapley value
    della somma è quindi la somma pesata degli Shapley value (additività e
    linearità), e la formula chiusa esiste se esiste per tutti gli addendi.
    """
    pesi = list(pesi) if pesi is not None else [1.0] * len(funzioni)
    if len(pesi) != len(funzioni):
        raise ValueError("servono tanti pesi quante funzioni")
    nome = nome or " + ".join(f"{p:g}*{f.nome}" for f, p in zip(funzioni, pesi))

    def valore(G, C):
        return sum(p * f.valore(G, C) for f, p in zip(funzioni, pesi))

    def combina_dict(dizionari):
        return {i: sum(p * d[i] for d, p in zip(dizionari, pesi)) for i in dizionari[0]}

    marginali = su_maschere = formula = None
    if all(f.marginali for f in funzioni):
        def marginali(G, ordine):
            return combina_dict([f.marginali(G, ordine) for f in funzioni])
    if all(f.su_maschere for f in funzioni):
        def su_maschere(G, nodi, maschere):
            return sum(p * f.su_maschere(G, nodi, maschere) for f, p in zip(funzioni, pesi))
    if all(f.formula for f in funzioni):
        def formula(G):
            return combina_dict([f.formula(G) for f in funzioni])
    return FunzioneCaratteristica(nome, valore, marginali, su_maschere, formula)


# ---------------------------------------------------------------------------
# Shapley value
# ---------------------------------------------------------------------------

# È una funzione che dà lo Shapley value con la formula veloce, se la scheda ce l'ha.
# NON ripiega su un altro metodo: se la formula manca (v_copertura) si ferma con un errore.
def shapley_formula(G: nx.Graph, v: FunzioneCaratteristica) -> dict:
    """Shapley value esatto in forma chiusa (solo se v ha una formula)."""
    if v.formula is None:
        raise ValueError(f"{v.nome} non ha una formula chiusa: usare shapley_esatto o Monte Carlo")
    return v.formula(controlla_grafo(G))


# È una funzione che calcola lo Shapley value preciso: dà un voto a TUTTI i gruppi possibili,
# poi per ogni nodo fa la media pesata di quanto migliora i gruppi in cui entra.
# NON va bene per reti grandi: i gruppi sono 2^n, quindi oltre 22 nodi si rifiuta.
# Esempio: rete A - B - C con v_copertura: A vale 1/6, B vale 4/6, C vale 1/6.
def shapley_esatto(G: nx.Graph, v: FunzioneCaratteristica) -> dict:
    """Shapley value esatto con la formula sui sottoinsiemi:

        phi_i = somma_{C senza i}  |C|! (n-|C|-1)! / n!  * (v(C + i) - v(C))

    Si calcola v una sola volta per ognuna delle 2^n coalizioni (in blocco con
    numpy, se v lo permette), poi ogni phi_i è una somma pesata. Con 20 nodi
    (il grafo della traccia) sono circa un milione di coalizioni: pochi secondi.
    """
    nodi = list(controlla_grafo(G).nodes)
    n = len(nodi)
    if n > MAX_NODI_ESATTO:
        raise ValueError(f"calcolo esatto su {n} nodi: 2^{n} coalizioni sono troppe "
                         f"(massimo {MAX_NODI_ESATTO}); usare shapley_monte_carlo")
    if n == 0:
        return {}
    maschere = np.arange(1 << n, dtype=np.int64)
    if v.su_maschere is not None:
        valori = np.asarray(v.su_maschere(G, nodi, maschere), dtype=float)
    else:  # ripiego generico: lento, va bene per pochi nodi
        valori = np.array([v.valore(G, frozenset(nodi[k] for k in range(n) if m >> k & 1))
                           for m in range(1 << n)], dtype=float)

    # dimensione di ogni coalizione (numero di bit a 1)
    dimensione = np.zeros(1 << n, dtype=np.int64)
    for k in range(n):
        dimensione += (maschere >> k) & 1
    # peso |C|! (n-|C|-1)! / n! per ogni dimensione possibile di C (senza i)
    peso = np.array([math.factorial(s) * math.factorial(n - s - 1) / math.factorial(n)
                     for s in range(n)])

    phi = {}
    for k, i in enumerate(nodi):
        senza_i = maschere[((maschere >> k) & 1) == 0]
        phi[i] = float(np.sum(peso[dimensione[senza_i]] * (valori[senza_i | (1 << k)] - valori[senza_i])))
    return phi


# È una funzione che stima lo Shapley value: mescola i nodi tante volte, ogni volta guarda
# quanto porta ognuno quando arriva, e alla fine fa la media.
# NON dà il valore preciso: più campioni, meno errore (per dimezzarlo ne servono 4 volte tanti).
# Va bene anche per reti grandi e per le funzioni senza formula.
def shapley_monte_carlo(G: nx.Graph, v: FunzioneCaratteristica, campioni: int = 1000,
                        seed: int | None = None) -> dict:
    """Stima Monte Carlo: media dei contributi marginali su ordini casuali.

    Lo Shapley value è il contributo marginale medio di i su tutti gli n!
    ordini di arrivo; qui si fa la media su `campioni` ordini estratti a caso.
    La stima è non distorta e l'errore scende come 1/sqrt(campioni). Ogni
    campione costa O(n + m) se v fornisce `marginali`.
    """
    if campioni < 1:
        raise ValueError("serve almeno un campione")
    rng = random.Random(seed)
    nodi = list(controlla_grafo(G).nodes)
    totale = {i: 0.0 for i in nodi}

    if v.marginali is not None:
        calcola = v.marginali
    else:  # ripiego generico: v valutata su ogni prefisso dell'ordine
        def calcola(G, ordine):
            contributi, prefisso = {}, set()
            precedente = v.valore(G, frozenset())
            for i in ordine:
                prefisso.add(i)
                attuale = v.valore(G, frozenset(prefisso))
                contributi[i] = attuale - precedente
                precedente = attuale
            return contributi

    for _ in range(campioni):
        ordine = nodi[:]
        rng.shuffle(ordine)
        for i, c in calcola(G, ordine).items():
            totale[i] += c
    return {i: t / campioni for i, t in totale.items()}


# ---------------------------------------------------------------------------
# Dallo Shapley value a un minimal network security set
# ---------------------------------------------------------------------------

# È una funzione che passa dalla classifica dei nodi a un minimal security set: prima aggiunge
# i nodi dal più importante finché tutto è coperto, poi toglie quelli di troppo dal meno importante.
# NON calcola lo Shapley value (lo riceve già pronto in phi) e NON garantisce l'insieme più
# piccolo possibile: garantisce che nessun nodo sia di troppo.
# Esempio: rete A - B - C con phi = 0.5, 1, 0.5: prende B, tutto è coperto, si ferma: {B}.
def minimal_set_da_shapley(G: nx.Graph, phi: dict) -> frozenset:
    """Un minimal NSS guidato dallo Shapley value.

    1. Costruzione: si scorrono i nodi dal più importante (phi più alto) e si
       aggiunge un nodo solo se copre almeno un arco ancora scoperto; ci si
       ferma quando tutti gli archi sono coperti.
    2. Potatura: si scorrono i nodi scelti dal meno importante e si toglie
       ogni nodo superfluo (tutti i vicini già nell'insieme).
    Una sola passata di potatura basta: togliendo nodi, un nodo già tenuto
    resta necessario (il suo vicino fuori resta fuori) e l'insieme resta un
    NSS (si tolgono solo nodi con tutti i vicini dentro).
    A parità di phi vale l'ordine di G.nodes, così il risultato è ripetibile.
    """
    posizione = {i: k for k, i in enumerate(controlla_grafo(G).nodes)}
    decrescente = sorted(G.nodes, key=lambda i: (-phi[i], posizione[i]))

    S: set = set()
    scoperti = G.number_of_edges()
    for i in decrescente:
        if scoperti == 0:
            break
        nuovi = sum(1 for j in G.neighbors(i) if j not in S)
        if nuovi > 0:
            S.add(i)
            scoperti -= nuovi

    for i in sorted(S, key=lambda i: (phi[i], posizione[i])):
        if all(j in S for j in G.neighbors(i)):
            S.discard(i)
    return frozenset(S)
