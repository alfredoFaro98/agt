"""Le richieste della traccia mostrate nei video di ripasso (richiesta dell'utente del 27/12).

Ogni sigla (le stesse di STATO_COMPITI.md; P è il problema iniziale) ha: la frase della
traccia, la stessa cosa detta con la città, l'etichetta breve, che cosa abbiamo fatto.
Le frasi sono citazioni: all'avvio si controlla che ogni pezzo (tra un "…" e l'altro)
sia davvero in documentazione/traccia-progetto.tex.
"""
import re
from pathlib import Path

CONSEGNE = {
    "P": ("il traffico su ogni arco sia controllato da almeno un nodo … trovare minimal network security sets",
          "Ogni strada deve avere la luce, e nessuna guardia deve essere di troppo.",
          "mettere in sicurezza la rete", "È il network security set minimale: tutto illuminato, nessuna guardia di troppo."),
    "S1": ("definire un gioco in cui i nodi sono i giocatori e i Pure Nash Equilibria del gioco corrispondono ai minimal network security sets",
           "Ogni posto decide per sé. Quando nessuno vuole più cambiare, le guardie sono quelle giuste.",
           "definire il gioco", "I giocatori sono i nodi, e gli equilibri sono proprio i set minimali."),
    "S2": ("una struttura dei payoff che incentivi i giocatori ad auto-organizzarsi",
           "Servono regole su costi e multe che spingano la città a sistemarsi da sola.",
           "definire i payoff", "La guardia costa mezza moneta, ogni propria strada buia ne costa una."),
    "S3": ("trovate un Pure Nash Equilibrium",
           "Bisogna mettere le guardie in modo che nessuno voglia cambiare idea.",
           "trovare un equilibrio", "La Best Response Dynamics lo trova in 2 giri: 13 nodi, controllati uno per uno."),
    "S4": ("algoritmi iterativi come Fictitious Play, Regret Matching e Best Response Dynamics … confrontare tutti e tre questi algoritmi e i loro output",
           "Ci sono tre modi di decidere: proviamoli tutti, e vediamo in che cosa sono diversi.",
           "confrontare i tre algoritmi", "240 partite, tutte in equilibrio. La BRD è più veloce, gli altri a volte usano meno guardie."),
    "C1": ("definire un gioco coalizionale che codifichi il problema del network security set",
           "I posti lavorano in squadra, ma il problema resta lo stesso.",
           "definire il gioco di squadra", "I giocatori sono i nodi, una coalizione è un gruppo di posti con la guardia."),
    "C2": ("una funzione caratteristica … che ci dica se la coalizione rappresenta un network security set o quanto è lontana da un security set",
           "Serve un giudice che dia un voto a ogni gruppo di guardie.",
           "dare un voto a ogni gruppo", "Il voto è massimo solo quando tutte le strade sono illuminate."),
    "C3": ("Esplorate diverse funzioni caratteristiche e ricordate che gli Shapley values sono additivi",
           "Si provano giudici diversi. E se il voto è una somma, i conti si fanno a pezzi.",
           "più giudici, e l'additività", "Tre giudici. Per i due che contano strade e posti c'è la formula veloce."),
    "C4": ("calcolatene lo Shapley value o una sua approssimazione con un approccio di Monte Carlo sampling",
           "Bisogna misurare il merito di ogni posto: tutto il conto, oppure un sondaggio.",
           "calcolare lo Shapley value", "Calcolato in modo esatto, con la formula veloce e con il Monte Carlo."),
    "C5": ("usate lo Shapley value per ottenere un minimal Network Security Set",
           "Con la classifica di merito si scelgono le guardie, senza averne di troppo.",
           "dal merito alle guardie", "Si chiama chi ha più merito, poi si toglie chi è di troppo."),
    "C6": ("Confrontate gli approcci e le soluzioni",
           "È meglio ognuno per sé, oppure la squadra? Si mettono a confronto.",
           "confrontare i due approcci", "Con pochi grandi incroci: 45 guardie con il merito, circa 50 con la BRD."),
    "M1": ("ogni giocatore abbia un budget … ogni vendor offra un solo tipo di servizio di sicurezza a un dato prezzo … e con un dato livello di sicurezza",
           "Ogni guardia ha un gruzzolo, ogni negozio un prezzo e una qualità: li decide la sorte.",
           "gruzzoli, prezzi e qualità a caso", "Gruzzoli e prezzi da 1 a 100, qualità da 1 a 10, tutti estratti a sorte."),
    "M2": ("Definite una utility che tenga conto sia dei prezzi rispetto ai budget dei giocatori … sia dei livelli di sicurezza dei servizi offerti",
           "Si dà un voto a ogni acquisto: conta la qualità, e conta quanto resta in tasca.",
           "definire la utility", "Metà qualità e metà gruzzolo che resta. Se il prezzo lo supera, non si compra."),
    "M3": ("Volete massimizzare il social welfare (somma delle utility)",
           "La somma dei voti di tutti deve essere la più grande possibile.",
           "massimizzare il social welfare", "Si trova sempre la somma più alta. «Chi prima arriva» si ferma a circa il 90%."),
    "M4": ("ogni vendor ha un numero infinito di articoli",
           "Primo caso: i magazzini sono pieni, ce n'è per tutti.",
           "caso 1, articoli infiniti", "Ognuno prende il negozio migliore fra quelli che può permettersi."),
    "M5": ("i vendor hanno un numero limitato di articoli",
           "Secondo caso: i pezzi sono pochi, e qualcuno può restare senza.",
           "caso 2, articoli limitati", "L'algoritmo ungherese assegna i pezzi guardando tutti insieme."),
}


def _traccia():
    """Il testo della traduzione senza macro e senza gli originali inglesi tra parentesi."""
    t = (Path(__file__).resolve().parents[1] / "documentazione" / "traccia-progetto.tex").read_text(encoding="utf-8")
    t = re.sub(r"\\t[PSCMG]\{([^{}]*)\}", r"\1", t.split(r"\begin{document}")[1])
    t = re.sub(r"\s*\(\\en\{[^{}]*\}\)", "", t)
    for _ in range(4):
        t = re.sub(r"\\(?:consegna|uline|en|textit)\{([^{}]*)\}", r"\1", t)
    return re.sub(r"[\s~]+", " ", t)


_T = _traccia()
for _s, (_frase, *_) in CONSEGNE.items():
    for _pezzo in _frase.split(" … "):
        assert _pezzo in _T, (_s, _pezzo)
