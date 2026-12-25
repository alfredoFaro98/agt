"""Punto 3 della traccia: assegnare i nodi del minimal set ai vendor.

IL PROBLEMA
-----------
Un planner deve assegnare i giocatori di un minimal network security set
(trovato con il punto 1 o il punto 2) a vendor di servizi di sicurezza.
Dati casuali, come chiede la traccia (con seed, per la ripetibilità):
    - ogni giocatore i ha un budget b_i, intero in [1, 100];
    - ogni vendor k offre un solo servizio, con prezzo p_k intero in [1, 100]
      e security level l_k intero in [1, 10].
Un vendor con p_k > b_i è INCOMPATIBILE con il giocatore i.

LA UTILITY
----------
Per una coppia compatibile (p_k <= b_i):

    u_ik = lam * (l_k / 10)  +  (1 - lam) * (1 - p_k / b_i)

    - l_k / 10: quanto è sicuro il servizio (tra 0.1 e 1);
    - 1 - p_k / b_i: la frazione di budget che resta (tra 0 e 1 - 1/b_i).
      Lo stesso prezzo pesa di più su chi ha meno budget;
    - lam in [0, 1] sceglie quanto conta la sicurezza rispetto al risparmio
      (default 0.5: contano allo stesso modo).
Chi resta unmatched ha utility 0. Con lam > 0 ogni coppia compatibile ha
utility > 0, quindi essere abbinati è sempre meglio che restare fuori.

L'OBIETTIVO: MASSIMIZZARE IL SOCIAL WELFARE (somma delle utility)
-----------------------------------------------------------------
Caso 1, articoli infiniti: i giocatori non si fanno concorrenza. Il welfare è
una somma di termini indipendenti, quindi l'ottimo assegna a ciascuno il suo
vendor compatibile migliore. Resta unmatched solo chi non può permettersi
nessun vendor (b_i < prezzo minimo).

Caso 2, articoli limitati (il vendor k ha c_k articoli): è un problema di
assegnamento con capacità (b-matching bipartito di peso massimo). Lo si
risolve in modo esatto riducendolo a un assegnamento classico:
    - ogni vendor k diventa c_k "caselle" con la stessa utility;
    - per ogni giocatore si aggiunge una casella "unmatched" con utility 0;
    - le coppie incompatibili hanno un valore enormemente negativo e non
      vengono mai scelte (esiste sempre la casella unmatched).
scipy.optimize.linear_sum_assignment (algoritmo ungherese) trova
l'assegnamento di valore massimo. Ora un giocatore può restare unmatched anche
per capacità esaurita.

Riferimento: assegna_greedy, in cui i giocatori scelgono uno alla volta, in
ordine casuale, il vendor migliore ancora disponibile. Serve a misurare quanto
welfare fa guadagnare l'ottimizzazione del planner.
"""
from __future__ import annotations

import random
from collections.abc import Hashable, Iterable
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment

Nodo = Hashable
Assegnazione = dict  # giocatore -> indice del vendor, oppure None (unmatched)

LAM = 0.5          # peso della sicurezza nella utility
_VIETATO = -1e9    # valore delle coppie incompatibili nell'assegnamento


# ---------------------------------------------------------------------------
# Istanza
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Istanza:
    """Dati del problema.

    budget    giocatore -> budget (intero in [1, 100])
    prezzo    prezzo di ogni vendor (lista, indice = vendor)
    livello   security level di ogni vendor (intero in [1, 10])
    capacita  articoli di ogni vendor; None = infiniti (caso 1)
    """
    budget: dict
    prezzo: tuple
    livello: tuple
    capacita: tuple | None = None

    @property
    def giocatori(self) -> list:
        return list(self.budget)

    @property
    def n_vendor(self) -> int:
        return len(self.prezzo)

    def con_capacita(self, capacita: Iterable[int] | None) -> "Istanza":
        """La stessa istanza con altre capacità (None = infinite)."""
        capacita = None if capacita is None else tuple(int(c) for c in capacita)
        if capacita is not None and (len(capacita) != self.n_vendor or min(capacita, default=0) < 0):
            raise ValueError("serve una capacità non negativa per ogni vendor")
        return Istanza(self.budget, self.prezzo, self.livello, capacita)


def genera_istanza(giocatori: Iterable[Nodo], n_vendor: int, seed: int | None = None,
                   capacita_max: int | None = None) -> Istanza:
    """Istanza casuale come nella traccia.

    Budget e prezzi interi in [1, 100], security level interi in [1, 10].
    capacita_max: None = articoli infiniti (caso 1); altrimenti ogni vendor
    ha un numero casuale di articoli in [1, capacita_max] (caso 2).
    """
    if n_vendor < 1:
        raise ValueError("serve almeno un vendor")
    rng = random.Random(seed)
    giocatori = list(giocatori)
    budget = {i: rng.randint(1, 100) for i in giocatori}
    prezzo = tuple(rng.randint(1, 100) for _ in range(n_vendor))
    livello = tuple(rng.randint(1, 10) for _ in range(n_vendor))
    capacita = None if capacita_max is None else tuple(rng.randint(1, capacita_max) for _ in range(n_vendor))
    return Istanza(budget, prezzo, livello, capacita)


# ---------------------------------------------------------------------------
# Utility e social welfare
# ---------------------------------------------------------------------------

def compatibile(budget: int, prezzo: int) -> bool:
    """Un servizio che costa più del budget è incompatibile."""
    return prezzo <= budget


def utility(budget: int, prezzo: int, livello: int, lam: float = LAM) -> float | None:
    """Utility del giocatore con quel budget per il servizio (prezzo, livello).

    None se il servizio è incompatibile (prezzo > budget).
    """
    if not 0 <= lam <= 1:
        raise ValueError("lam deve stare in [0, 1]")
    if not compatibile(budget, prezzo):
        return None
    return lam * livello / 10 + (1 - lam) * (1 - prezzo / budget)


def matrice_utility(istanza: Istanza, lam: float = LAM) -> np.ndarray:
    """Matrice giocatori x vendor delle utility; -inf per le coppie incompatibili."""
    U = np.full((len(istanza.budget), istanza.n_vendor), -np.inf)
    for r, i in enumerate(istanza.giocatori):
        for k in range(istanza.n_vendor):
            u = utility(istanza.budget[i], istanza.prezzo[k], istanza.livello[k], lam)
            if u is not None:
                U[r, k] = u
    return U


def social_welfare(istanza: Istanza, assegnazione: Assegnazione, lam: float = LAM) -> float:
    """Somma delle utility; gli unmatched contano 0."""
    totale = 0.0
    for i, k in assegnazione.items():
        if k is not None:
            u = utility(istanza.budget[i], istanza.prezzo[k], istanza.livello[k], lam)
            if u is None:
                raise ValueError(f"il giocatore {i} è assegnato a un vendor incompatibile")
            totale += u
    return totale


def is_ammissibile(istanza: Istanza, assegnazione: Assegnazione) -> bool:
    """Ogni giocatore compare una volta, solo coppie compatibili, capacità rispettate."""
    if set(assegnazione) != set(istanza.budget):
        return False
    usati = [0] * istanza.n_vendor
    for i, k in assegnazione.items():
        if k is None:
            continue
        if not compatibile(istanza.budget[i], istanza.prezzo[k]):
            return False
        usati[k] += 1
    return istanza.capacita is None or all(u <= c for u, c in zip(usati, istanza.capacita))


def motivi_unmatched(istanza: Istanza, assegnazione: Assegnazione) -> dict:
    """Perché ogni unmatched è rimasto fuori: 'budget' (nessun vendor compatibile)
    oppure 'capacità' (c'erano vendor compatibili, ma gli articoli sono finiti
    o sono andati ad altri)."""
    prezzo_min = min(istanza.prezzo)
    return {i: ("budget" if istanza.budget[i] < prezzo_min else "capacità")
            for i, k in assegnazione.items() if k is None}


# ---------------------------------------------------------------------------
# Caso 1: articoli infiniti
# ---------------------------------------------------------------------------

def assegna_capacita_infinita(istanza: Istanza, lam: float = LAM) -> Assegnazione:
    """Ottimo del caso 1: ognuno prende il suo vendor compatibile migliore.

    Il welfare è una somma di termini che dipendono ciascuno da un solo
    giocatore, quindi massimizzare ogni termine massimizza la somma.
    A parità di utility vince il vendor con indice più basso.
    """
    U = matrice_utility(istanza, lam)
    assegnazione = {}
    for r, i in enumerate(istanza.giocatori):
        k = int(np.argmax(U[r]))
        assegnazione[i] = k if np.isfinite(U[r, k]) else None
    return assegnazione


# ---------------------------------------------------------------------------
# Caso 2: articoli limitati
# ---------------------------------------------------------------------------

def assegna_capacita_limitata(istanza: Istanza, lam: float = LAM) -> Assegnazione:
    """Ottimo del caso 2: b-matching di peso massimo, ridotto a un assegnamento.

    Colonne della matrice: per ogni vendor k, min(c_k, n) caselle (più di n
    articoli non servono), più n caselle "unmatched" a utility 0. Le coppie
    incompatibili valgono _VIETATO; una soluzione senza coppie vietate esiste
    sempre (tutti unmatched), quindi l'ottimo non le usa mai.
    Senza capacità (istanza.capacita = None) coincide con il caso 1.
    """
    giocatori = istanza.giocatori
    n = len(giocatori)
    if n == 0:
        return {}
    capacita = istanza.capacita or (n,) * istanza.n_vendor
    U = matrice_utility(istanza, lam)
    U = np.where(np.isfinite(U), U, _VIETATO)

    vendor_di_colonna = [k for k in range(istanza.n_vendor) for _ in range(min(capacita[k], n))]
    colonne = U[:, vendor_di_colonna] if vendor_di_colonna else np.empty((n, 0))
    valori = np.hstack([colonne, np.zeros((n, n))])  # + n caselle unmatched

    righe, scelte = linear_sum_assignment(valori, maximize=True)
    assegnazione = {}
    for r, col in zip(righe, scelte):
        i = giocatori[r]
        if col < len(vendor_di_colonna) and valori[r, col] > _VIETATO / 2:
            assegnazione[i] = vendor_di_colonna[col]
        else:
            assegnazione[i] = None
    return assegnazione


def assegna_greedy(istanza: Istanza, seed: int | None = None, lam: float = LAM) -> Assegnazione:
    """Riferimento: i giocatori arrivano in ordine casuale e ognuno prende il
    vendor compatibile migliore che ha ancora articoli. Con capacità infinite
    coincide con l'ottimo; con capacità limitate in genere è peggiore."""
    rng = random.Random(seed)
    U = matrice_utility(istanza, lam)
    rimasti = list(istanza.capacita) if istanza.capacita is not None else None
    riga = {i: r for r, i in enumerate(istanza.giocatori)}
    ordine = istanza.giocatori
    rng.shuffle(ordine)
    assegnazione = {}
    for i in ordine:
        migliore = None
        for k in range(istanza.n_vendor):
            if not np.isfinite(U[riga[i], k]) or (rimasti is not None and rimasti[k] == 0):
                continue
            if migliore is None or U[riga[i], k] > U[riga[i], migliore]:
                migliore = k
        assegnazione[i] = migliore
        if migliore is not None and rimasti is not None:
            rimasti[migliore] -= 1
    return {i: assegnazione[i] for i in istanza.giocatori}
