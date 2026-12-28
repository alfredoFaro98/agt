"""Video di ripasso, consegna S4: i tre algoritmi raccontati come tre modi di ragionare.

Partite vere sulla cittadina: fictitious_play (seed 92, e senza inerzia) e
regret_matching (seed 289); i confronti vengono da results/strategico_confronto.csv.
"""
from manim import DOWN, Create, FadeIn, FadeOut, VGroup

from racconto import (BLU, CITTA, GIALLO, GRIGIO, POSTI, ROSSO, VERDE, Puntata, T, archi_scoperti,
                      is_minimal, it, monete, st, tabella)

SEED_FP, SEED_RM = 92, 289


class Modi1(Puntata):
    """Fictitious Play: il quaderno, e perché serve la moneta."""

    def conti(self, storia, k):
        """Quaderni prima della notte k: quante notti ogni posto ha avuto la guardia."""
        return {n: sum(n in S for S in storia[:k]) for n in CITTA}

    def attesa(self, storia, k, n):
        q = self.conti(storia, k)
        return st.ALFA * sum(1 - q[v] / k for v in CITTA.neighbors(n))

    def pagina(self, storia, k, n):
        """Il quaderno di n prima della notte k."""
        q, multa = self.conti(storia, k), self.attesa(storia, k, n)
        voci = [(v, f"{q[v]} notti su {k}", GIALLO) for v in CITTA.neighbors(n)]
        r = self.righe(voci, y=2.0)
        r.append(T("I vicini avevano la guardia:", 19, GRIGIO).move_to([4.85, 2.5, 0]))
        r += self.righe([("Multa che mi aspetto", it(multa), VERDE if multa < st.C else ROSSO), ("Costo guardia", it(st.C), GIALLO)], y=0.3)
        return r

    def construct(self):
        self.titolo("Tre modi di decidere", "Punto 1: la stessa città, tre teste diverse")
        self.citta()
        self.mostra_citta()
        self.consegna("S4")
        self.narra("Ricordi la città? La guardia costa mezza moneta, ogni propria strada buia una moneta di multa.")
        self.narra("Finora si decideva uno alla volta, guardando che cosa fanno i vicini adesso.")
        self.narra("È il modo più semplice, ma non l'unico. La traccia ne nomina altri due: vediamoli.")
        self.narra("Secondo modo: non fidarsi di una notte sola. Ognuno tiene un quaderno sui vicini.")
        self.narra("Ci scrive quante notti hanno avuto la guardia. Se succede spesso, si aspetta che succeda ancora.")
        self.narra("E stavolta decidono tutti nello stesso momento, senza aspettare il proprio turno.")

        secco = st.fictitious_play(CITTA, seed=1, inerzia=0.0, iterazioni=500)
        assert not secco.convergenza
        h = secco.storia
        assert all(set(S) == set(CITTA) for S in h[1:5]) and set(h[5]) == {"Piazza"}
        self.vai(h[1])
        self.narra("Prima notte: nei quaderni c'è scritto solo «buio». Così mettono la guardia tutti e sei, insieme!")
        self.quadro("Il quaderno del Ponte", *self.pagina(h, 5, "Ponte"))
        self.narra("Dopo qualche notte i quaderni dicono: «i vicini ce l'hanno quasi sempre, la mia non serve».")
        self.vai(h[5])
        buie = len(archi_scoperti(CITTA, h[5]))
        assert buie == 3
        self.quadro()
        self.narra("E la tolgono in cinque, di nuovo tutti insieme. Tre strade tornano buie!")
        self.narra("Come due persone sulla porta: «prego», «prego»... In 500 notti di prova non si sono mai fermati.")
        self.narra("Il rimedio è semplice: ogni notte ognuno lancia una moneta. Testa: resto come sono. Croce: apro il quaderno.", 0.5)
        self.narra("Così non si muovono più tutti insieme. Riproviamo dall'inizio.")
        self.vai(())

        ris = st.fictitious_play(CITTA, seed=SEED_FP)
        h = ris.storia
        assert ris.convergenza and ris.iterazioni == 5 and [len(S) for S in h] == [0, 5, 6, 6, 6, 3]
        for k in range(1, 5):
            self.vai(h[k])
            q = self.conti(h, k + 1)
            self.quadro(f"Notte {k}", *self.righe([(n, f"{q[n]} su {k + 1}", GIALLO) for n in POSTI], y=1.95),
                        T("notti con la guardia finora", 18, GRIGIO).move_to([4.85, 2.5, 0]), subito=k > 1)
            if k == 1:
                assert h[0] == frozenset() and "Mulino" not in h[1]
                self.narra("Notte 1: cinque guardie. Al Mulino è uscita testa, ed è rimasto senza.")
                self.narra("I quaderni contano anche la notte 0, quando era tutto buio: per questo dicono «su 2».")
            elif k == 2:
                self.narra("Notte 2: arriva anche il Mulino. Le guardie sono sei, e i quaderni si riempiono.")
            else:
                self.wait(1)
        a = self.cerchio("Ponte")
        self.quadro("Il quaderno del Ponte", *self.pagina(h, 5, "Ponte"))
        self.play(Create(a), run_time=0.3)
        assert self.attesa(h, 5, "Ponte") < st.C and "Ponte" not in h[5]
        self.narra("Notte 5. Il Ponte legge: i due vicini avevano la guardia 4 notti su 5. Si aspetta poca multa.")
        self.narra("Ogni vicino è mancato 1 notte su 5. Conta un quinto di multa per ciascuno: 0,2 più 0,2 fa 0,4.")
        self.narra("La multa che si aspetta è 0,4: meno della guardia, che costa 0,5. La manda a casa.")
        self.play(FadeOut(a), run_time=0.2)
        self.zitto()
        a = self.cerchio("Forno")
        self.quadro("Il quaderno del Forno", *self.pagina(h, 5, "Forno"))
        self.play(Create(a), run_time=0.3)
        assert abs(self.attesa(h, 5, "Forno") - 0.6) < 1e-9 and "Forno" in h[5]
        self.narra("Il Forno si fida meno del Mulino, che ha cominciato una notte dopo ed è mancato 2 notti su 5.")
        self.narra("Per lui la multa attesa è 0,2 più 0,4, cioè 0,6: più della guardia. Lui la tiene.")
        self.play(FadeOut(a), run_time=0.2)
        self.zitto()
        a = self.cerchio("Porto")
        self.quadro("Il quaderno del Porto", *self.pagina(h, 5, "Porto"))
        self.play(Create(a), run_time=0.3)
        assert self.attesa(h, 5, "Porto") < st.C and "Porto" in h[5]
        self.narra("Il Porto vorrebbe toglierla, ma gli esce testa: resta com'è. Per fortuna!")
        self.play(FadeOut(a), run_time=0.2)
        self.quadro()
        self.vai(h[5])
        assert is_minimal(CITTA, h[5]) and self.S == {"Forno", "Piazza", "Porto"}
        self.narra("Restano tre guardie: tutto illuminato e nessuna di troppo. Da qui nessuno cambia più.", 1)


class Modi2(Puntata):
    """Regret Matching: il rimpianto."""

    def construct(self):
        ris = st.regret_matching(CITTA, seed=SEED_RM)
        h = ris.storia
        assert ris.convergenza and [len(S) for S in h] == [0, 4, 4, 4, 3, 3, 3]
        # rimpianti ricostruiti notte per notte e confrontati con quelli dell'algoritmo
        D, passi = {n: [0.0, 0.0] for n in CITTA}, []
        for S in h:
            s = st.profilo_da_insieme(CITTA, S)
            for n in CITTA:
                D[n][s[n]] += st.payoff_azione(CITTA, s, n, 1 - s[n]) - st.payoff_azione(CITTA, s, n, s[n])
            passi.append({n: D[n][s[n]] for n in CITTA})
        assert D == ris.extra["rimpianti"]

        self.citta()
        self.mostra_citta()
        self.consegna("S4", subito=True)
        self.narra("Terzo modo di decidere: il rimpianto.")
        self.narra("Dopo ogni notte ognuno si chiede: «quanto avrei risparmiato, facendo l'altra cosa?»")
        self.quadro("Il rimpianto", *self.righe([(n, it(passi[0][n]), GIALLO) for n in POSTI], y=1.95),
                    T("monete che avrei risparmiato", 18, GRIGIO).move_to([4.85, 2.5, 0]))
        assert passi[0]["Piazza"] == 3.5
        self.narra("Notte 0, tutto buio. La Piazza ha pagato 4 monete di multa: con la guardia ne spendeva mezza.")
        self.narra("Avrebbe risparmiato 3 monete e mezza: è il rimpianto più grande della città.")
        self.narra("Più rimpianto hai, più è probabile che cambi idea. Probabile, non sicuro: decide il dado.")
        self.vai(h[1])
        assert self.S == {"Forno", "Piazza", "Porto", "Scuola"} and is_minimal(CITTA, h[4])
        self.quadro()
        self.narra("Notte 1: il dado fa entrare quattro guardie. Le strade sono già tutte illuminate.")
        a = self.cerchio("Scuola")
        self.play(Create(a), run_time=0.3)
        self.narra("Però alla Scuola la guardia non serve: Piazza e Porto le illuminano già le strade.")
        for k in (1, 2, 3):
            assert abs(passi[k]["Scuola"] - 0.5 * k) < 1e-9
            self.quadro(f"La Scuola, notte {k}", T("rimpianto accumulato", 21, GRIGIO).move_to([4.85, 1.9, 0]),
                        monete(passi[k]["Scuola"]).move_to([4.85, 1.2, 0]), T(it(passi[k]["Scuola"]), 34, GIALLO, weight="BOLD").move_to([4.85, 0.4, 0]), subito=k > 1)
            self.narra({1: "Paga mezza moneta per niente. Il rimpianto comincia a crescere...",
                        2: "...un'altra notte, un'altra mezza moneta. Il dado però dice ancora di no.",
                        3: "Terza notte: il rimpianto è a una moneta e mezza."}[k])
        self.vai(h[4])
        self.play(FadeOut(a), run_time=0.3)
        self.quadro()
        self.narra("Finalmente il dado dice sì, e la guardia della Scuola torna a casa.")
        assert any(v > 0 for v in passi[4].values()) and all(v <= 0 for v in passi[6].values())
        self.zitto()
        for k in (4, 5, 6):  # i rimpianti veri, notte per notte, finché sono tutti a zero
            self.quadro(f"Rimpianti, notte {k}", *self.righe([(n, it(max(passi[k][n], 0)), GIALLO if passi[k][n] > 0 else VERDE) for n in POSTI], y=1.95), subito=k > 4)
            if k == 4:
                assert [n for n in POSTI if passi[4][n] > 0] == ["Scuola"] and [passi[j]["Scuola"] for j in (4, 5, 6)] == [1.0, 0.5, 0.0]
                self.narra("Alla Scuola resta un vecchio rimpianto: quello della notte 0, quando era al buio senza guardia.")
                self.narra("Ora però stare senza le conviene. Ogni notte che passa, quel rimpianto cala di mezza moneta.")
            else:
                self.wait(1.5)
        self.narra("Quando nessuno rimpiange più la propria scelta, la città è ferma. Di nuovo tre guardie!", 0.5)
        self.narra("Qui è andata di lusso: sei notti. Di solito, con il dado, ce ne vogliono molte di più.", 0.5)


class Modi3(Puntata):
    """Il confronto sui risultati veri, poi le parole dell'esame."""

    def construct(self):
        righe = tabella("strategico_confronto.csv")
        nomi = [("BRD", "Guardo adesso", BLU), ("Fictitious Play", "Leggo il quaderno", GIALLO), ("Regret Matching", "Seguo il rimpianto", VERDE)]

        def voci(inizio, colonna):
            return [(nome, float(next(r for r in righe if r["grafo"].startswith(inizio) and r["algoritmo"] == a)[colonna]), c) for a, nome, c in nomi]

        self.consegna("S4", subito=True)
        scritte = VGroup(*[T(nome, 40, c, weight="BOLD") for _, nome, c in nomi]).arrange(DOWN, buff=0.6).move_to([0, 0.8, 0])
        self.play(FadeIn(scritte))
        self.narra("Quale dei tre conviene? Li abbiamo messi alla prova: 20 partite ciascuno, su 4 tipi di città.")
        fermate = sum(int(r["convergenze"]) for r in righe)
        assert fermate == 240 == sum(int(r["minimali"]) for r in righe) and len(righe) == 12
        self.narra("Prima notizia: 240 partite su 240 si sono fermate, sempre senza guardie di troppo.")
        self.play(FadeOut(scritte), run_time=0.4)
        v = voci("Assignment", "iter_media")
        g = self.barre("Città della traccia: notti per fermarsi (media)", v, 130)
        self.narra("Chi guarda il presente si ferma quasi subito. Il quaderno è più lento, il rimpianto molto di più.", 1)
        self.play(FadeOut(g))
        v = voci("Barabási", "dim_media")
        g = self.barre("Città da 100 posti con pochi grandi incroci: guardie (media)", v, 60)
        assert v[1][1] < v[2][1] < v[0][1]
        self.narra("Ma la fretta si paga. In una città dove pochi posti hanno tantissime strade...")
        self.narra("...chi decide subito usa circa 50 guardie, gli altri due circa 45. Pensarci di più fa risparmiare.", 1)
        self.play(FadeOut(g))
        self.pulisci()
        self.dizionario([
            ("guardo che cosa fanno adesso", "Best Response Dynamics", "Rispondere a quello che i vicini fanno adesso è la Best Response Dynamics."),
            ("leggo il quaderno", "Fictitious Play", "Rispondere a quello che hanno fatto in media finora è il Fictitious Play."),
            ("la moneta che mi fa restare fermo", "inerzia", "La moneta che ogni tanto fa restare fermi si chiama inerzia."),
            ("seguo il rimpianto", "Regret Matching", "Cambiare in proporzione al rimpianto è il Regret Matching."),
        ])
        self.narra("Tre teste diverse, stesso traguardo: un Pure Nash Equilibrium. Il punto 1 finisce qui.", 1)
        self.pulisci()
