"""Video di ripasso, punto 2: coalizioni, characteristic function e Shapley value.

Tutti i valori vengono da progetto/src/coalizionale.py e da progetto/results.
"""
from itertools import permutations
from math import factorial

from manim import DOWN, Create, FadeIn, FadeOut, VGroup

from racconto import (BIANCO, BLU, CITTA, GIALLO, GRIGIO, POSTI, ROSSO, VERDE, Puntata, T,
                      is_minimal, is_security_set, it, st, tabella)
from s0_storia import G_TRACCIA, art
from src import coalizionale as co

ESATTO = {v.nome: co.shapley_esatto(CITTA, v) for v in co.FUNZIONI.values()}


class Merito1(Puntata):
    """Il gruppo e i tre giudici."""

    def giudizio(self, C, quanti=3):
        nss = co.V_COPERTURA(CITTA, C) == 1
        voci = [("Tutto illuminato?", "sì" if nss else "no", VERDE if nss else ROSSO),
                ("Strade illuminate", f"{co.V_ARCHI(CITTA, C):.0f} su {CITTA.size()}", GIALLO),
                ("Posti al sicuro", f"{co.V_PROTETTI(CITTA, C):.0f} su {len(CITTA)}", BLU)]
        return self.righe(voci[:quanti], y=2.2, passo=0.9, size=23)

    def construct(self):
        self.titolo("Chi conta di più?", "Punto 2: la città lavora in squadra")
        self.citta()
        self.mostra_citta()
        self.consegna("C1")
        self.narra("Il sindaco è tornato dalle vacanze. Stavolta nessuno decide da solo: si lavora in squadra.")
        self.narra("Prendiamo un gruppo di posti: chi è nel gruppo mette la guardia. Per esempio Piazza e Porto.")
        self.vai({"Piazza", "Porto"})
        self.consegna("C2")
        self.narra("È un buon gruppo? Serve un giudice che dia un voto a ogni gruppo possibile.")
        self.quadro("Primo giudice", *self.giudizio(self.S, 1))
        assert not is_security_set(CITTA, self.S)
        self.narra("Il primo giudice è severo: 1 se tutte le strade sono illuminate, 0 altrimenti. Qui dà 0.")
        self.narra("Ma manca una strada sola! Un voto così non dice quanto ci siamo andati vicino.")
        self.consegna("C3")
        self.quadro("Secondo giudice", *self.giudizio(self.S, 2))
        assert co.V_ARCHI(CITTA, self.S) == 6
        self.narra("Il secondo giudice conta le strade illuminate: 6 su 7. Quella che manca va dal Mulino al Forno.")
        self.quadro("Terzo giudice", *self.giudizio(self.S))
        assert co.V_PROTETTI(CITTA, self.S) == 4
        self.narra("Il terzo conta i posti al sicuro: chi ha la guardia, oppure ha tutti i vicini con la guardia.")
        cerchi = [self.cerchio(n, VERDE) for n in ("Piazza", "Porto", "Ponte", "Scuola")]
        self.play(*[Create(c) for c in cerchi])
        self.narra("Quattro su sei. Ponte e Scuola non hanno la guardia, ma le loro strade sono tutte illuminate.")
        self.play(*[FadeOut(c) for c in cerchi])
        self.vai({"Piazza", "Porto", "Forno"})
        self.quadro("I tre giudici", *self.giudizio(self.S), subito=True)
        assert co.V_COPERTURA(CITTA, self.S) == 1 and co.V_ARCHI(CITTA, self.S) == 7 and co.V_PROTETTI(CITTA, self.S) == 6
        self.narra("Se si aggiunge il Forno, tutti e tre danno il voto massimo.")
        self.narra("I tre giudici ragionano in modo diverso, ma il massimo lo danno solo quando è tutto illuminato.", 0.5)
        self.narra("Ora la domanda del sindaco: di quel voto, quanto è merito di ciascuno?", 0.5)


class Merito2(Puntata):
    """Il merito: contributo medio su tutti gli ordini di arrivo."""

    def arrivi(self, ordine, frasi):
        """Le guardie arrivano nell'ordine dato; il cartello segna le strade accese da ognuna."""
        contributi = co.V_ARCHI.marginali(CITTA, ordine)
        fatti = []
        for n in ordine:
            self.vai(self.S | {n}, 0.6)
            fatti.append((n, f"+{contributi[n]:.0f}", GIALLO if n == "Piazza" else BIANCO))
            self.quadro("Strade accese da...", *self.righe(fatti), subito=len(fatti) > 1)
            if n in frasi:
                self.narra(frasi[n])
            else:
                self.wait(0.5)
        return contributi

    def construct(self):
        self.citta()
        self.mostra_citta()
        self.consegna("C4")
        self.narra("Per misurare il merito facciamo entrare le guardie una alla volta. Vale il secondo giudice.")
        self.narra("Ognuna guadagna un punto per ogni strada che accende lei, cioè che prima era buia.")
        c = self.arrivi(["Piazza", "Porto", "Forno", "Mulino", "Ponte", "Scuola"], {
            "Piazza": "La Piazza entra per prima e accende quattro strade: 4 punti.",
            "Porto": "Il Porto ne accende altre due.",
            "Forno": "Il Forno accende l'ultima. Per chi arriva dopo non resta niente."})
        assert [c[n] for n in ("Piazza", "Porto", "Forno", "Mulino")] == [4, 2, 1, 0]
        self.narra("Quindi la Piazza vale 4? Un momento: è stata fortunata, è entrata per prima.")
        self.quadro()
        self.vai(())
        self.narra("Rifacciamolo con la Piazza per ultima.")
        c = self.arrivi(["Mulino", "Ponte", "Forno", "Scuola", "Porto", "Piazza"], {})
        assert c["Piazza"] == 0
        self.narra("Stavolta trova tutto già acceso: 0 punti. Stesso posto, merito opposto!")
        ordini = list(permutations(CITTA))
        assert len(ordini) == 720
        media = {n: sum(co.V_ARCHI.marginali(CITTA, list(o))[n] for o in ordini) / 720 for n in CITTA}
        assert all(abs(media[n] - ESATTO["v_archi"][n]) < 1e-9 for n in CITTA)
        self.narra("L'unico modo giusto è provare tutti gli ordini di arrivo e fare la media. Con 6 posti sono 720.")
        self.quadro("Il merito medio", *self.righe([(n, it(media[n]), GIALLO if n == "Piazza" else BIANCO) for n in POSTI]))
        assert abs(media["Piazza"] - 2) < 1e-9 and all(abs(media[n] - 1) < 1e-9 for n in CITTA if n != "Piazza")
        self.narra("Ecco il merito giusto: 2 punti alla Piazza, 1 a tutti gli altri.", 0.5)

        self.consegna("C3")
        self.narra("Per fortuna c'è una scorciatoia. Guardiamo una strada sola, quella tra Ponte e Porto.")
        self.quadro()
        self.vai(())
        self.vai({"Ponte"})
        self.narra("La accende chi arriva prima dei due. Metà delle volte è il Ponte, metà delle volte il Porto.")
        self.narra("Quindi quella strada vale mezzo punto a testa. E lo stesso vale per ogni strada.")
        self.vai({"Piazza"})
        self.narra("La Piazza ha quattro strade: quattro mezzi punti fanno 2. Gli altri ne hanno due: fanno 1.")
        assert all(co.shapley_formula(CITTA, co.V_ARCHI)[n] == CITTA.degree(n) / 2 for n in CITTA)
        self.narra("Niente 720 prove: basta contare le strade e dividere per due.", 0.5)

        self.consegna("C4")
        self.narra("La scorciatoia però non c'è per tutti i giudici: per il primo, quello severo, non l'abbiamo trovata.")
        assert 2.4e18 < factorial(20) < 2.5e18
        self.narra("E con i 20 posti della traccia gli ordini sono 2,4 miliardi di miliardi. Provarli tutti è impossibile.")
        self.narra("Allora si fa come nei sondaggi: si pescano a caso un po' di ordini, e si fa la media su quelli.")
        voci, errori = [], []
        for N in (10, 100, 1000, 10000):
            stima = co.shapley_monte_carlo(CITTA, co.V_ARCHI, N, seed=0)
            errori.append(max(abs(stima[n] - media[n]) for n in CITTA))
            voci.append((f"{N} ordini", it(errori[-1], 2), GIALLO))
        assert errori == sorted(errori, reverse=True)
        self.quadro("Quanto sbaglio?", *self.righe(voci, y=1.8), T("errore più grande, in punti", 18, GRIGIO).move_to([4.85, 2.4, 0]))
        self.narra("Proviamo sulla cittadina, dove sappiamo la risposta. Più ordini si pescano, meno si sbaglia.", 1)


class Merito3(Puntata):
    """Dalla classifica alle guardie, confronto e parole dell'esame."""

    def squadra(self, nome, frase_salta=None):
        """Segue la costruzione di minimal_set_da_shapley mostrando chi entra e chi viene saltato."""
        phi = ESATTO[nome]
        posizione = {n: k for k, n in enumerate(CITTA)}
        ordine = sorted(CITTA, key=lambda n: (-round(phi[n], 9), posizione[n]))
        self.quadro("La classifica", *self.righe([(f"{k}. {n}", it(phi[n], 2), GIALLO) for k, n in enumerate(ordine, 1)]))
        self.wait(1.5)
        S = set()
        for n in ordine:
            if is_security_set(CITTA, S):
                break
            a = self.cerchio(n)
            self.play(Create(a), run_time=0.3)
            if any(v not in S for v in CITTA.neighbors(n)):
                S.add(n)
                self.vai(S)
                self.wait(0.4)
            elif frase_salta:
                self.narra(frase_salta.format(art(n, True)))
            self.play(FadeOut(a), run_time=0.2)
        # con phi arrotondato i pari merito non dipendono dagli errori di macchina
        assert S == set(co.minimal_set_da_shapley(CITTA, {n: round(x, 9) for n, x in phi.items()}))
        assert is_minimal(CITTA, S) and st.is_pure_nash(CITTA, st.profilo_da_insieme(CITTA, S))
        return S

    def construct(self):
        self.citta()
        self.mostra_citta()
        self.consegna("C5")
        self.narra("Abbiamo una classifica di merito. Usiamola per scegliere le guardie.")
        self.narra("Si chiama il primo in classifica, poi il secondo... finché tutte le strade sono illuminate.")
        self.narra("E a pari merito? Si segue semplicemente l'ordine dell'elenco.")
        S = self.squadra("v_archi", "{} si salta: le sue strade sono già tutte illuminate.")
        assert len(S) == 4
        self.narra("Quattro guardie, scelte con la classifica del giudice che conta le strade.")
        self.narra("Alla fine si controlla se qualcuna è diventata di troppo, e nel caso si manda a casa. Qui servono tutte.")
        self.narra("E se cambiamo giudice? Usiamo quello che conta i posti al sicuro.")
        self.narra("Il metodo è lo stesso: tutti gli ordini di arrivo, e poi la media.")
        self.narra("Solo che adesso si guadagna un punto per ogni posto messo al sicuro, non per ogni strada accesa.")
        self.vai(())
        S = self.squadra("v_protetti")
        assert len(S) == 3 and ESATTO["v_protetti"]["Porto"] > ESATTO["v_protetti"]["Ponte"]
        self.narra("Lui premia anche il Porto, e bastano tre guardie. Giudice diverso, squadra diversa.")
        # con un altro ordine dell'elenco anche v_archi dà 3 guardie
        H = CITTA.__class__()
        H.add_nodes_from(["Piazza", "Porto", "Mulino", "Ponte", "Forno", "Scuola"])
        H.add_edges_from(CITTA.edges)
        assert len(co.minimal_set_da_shapley(H, co.shapley_formula(H, co.V_ARCHI))) == 3
        self.narra("Attenzione però: con il giudice delle strade cinque posti erano a pari merito, e ha deciso l'elenco.")
        self.narra("Con un elenco in un altro ordine ne sarebbero bastate tre anche a lui. È un esempio, non una gara.")
        self.narra("In tutti e due i casi nessuna è di troppo. Quindi, come nel punto 1, nessuno vorrebbe cambiare idea.", 0.5)
        self.pulisci()

        righe = tabella("coalizionale_confronto.csv")

        def dim(grafo, metodo):
            return float(next(r for r in righe if r["grafo"].startswith(grafo) and r["metodo"].startswith(metodo))["dim_media"])

        v = [("A caso", dim("Barabási", "Random"), GRIGIO), ("Ognuno per sé (guardo adesso)", dim("Barabási", "BRD"), BLU),
             ("Classifica di merito", dim("Barabási", "Shapley v_archi"), GIALLO), ("Ognuno per sé (quaderno)", dim("Barabási", "Fictitious"), VERDE)]
        self.consegna("C6")
        self.narra("Funziona anche in grande? Città da 100 posti, dove pochi incroci hanno tantissime strade.")
        g = self.barre("Quante guardie servono (media)", v, 62)
        assert v[2][1] == 45 and v[0][1] > 50 and v[1][1] > 50
        self.narra("Con la classifica 45 guardie, quasi come con il quaderno. Scegliendo a caso, più di 50.", 1)
        self.play(FadeOut(g))
        phi = co.shapley_formula(G_TRACCIA, co.V_ARCHI)
        assert set(phi.values()) == {1.5}
        t = VGroup(T("Città della traccia", 30, weight="BOLD"), T("3 strade per ogni posto", 26, GRIGIO),
                   T("merito: 1,5 per tutti", 34, GIALLO, weight="BOLD")).arrange(DOWN, buff=0.4).move_to([0, 1, 0])
        self.play(FadeIn(t))
        self.narra("C'è un limite. Nella città della traccia ogni posto ha tre strade: contando le strade, tutti pari merito.")
        self.narra("Una classifica dove sono tutti primi non aiuta a scegliere. Il merito serve quando i posti sono diversi.", 0.5)
        self.pulisci()
        self.dizionario([
            ("un gruppo di posti", "coalizione", "Un gruppo di posti che lavorano insieme è una coalizione."),
            ("il giudice", "characteristic function", "Il giudice che dà un voto a ogni gruppo è la characteristic function."),
            ("i punti di chi entra", "contributo marginale", "I punti che porta chi entra sono il suo contributo marginale."),
            ("il merito medio", "Shapley value", "La media su tutti gli ordini di arrivo è lo Shapley value."),
            ("sommare strada per strada", "additività", "Calcolare il merito strada per strada e poi sommare si può perché lo Shapley value è additivo."),
            ("pescare ordini a caso", "Monte Carlo sampling", "E stimarlo su ordini pescati a caso è il Monte Carlo sampling."),
        ])
        self.pulisci()
