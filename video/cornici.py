"""Introduzione e conclusione di ogni video di ripasso (richiesta dell'utente del 27/12).

I cinque video sono uno stack: ogni piano si appoggia su quello sotto.
IntroN: a che punto siamo, che cosa chiede la traccia, che cosa si capirà.
FineN: che cosa si è imparato, le richieste della traccia con la risposta e la domanda che porta al video successivo. I numeri si controllano con gli assert.
"""
from textwrap import wrap

from manim import DOWN, LEFT, RIGHT, UP, Circle, DashedLine, FadeIn, FadeOut, Line, RoundedRectangle, VGroup

from consegne import CONSEGNE
from racconto import BIANCO, BLU, GIALLO, GRIGIO, ROSSO, VERDE, Puntata, T, is_minimal, st, tabella
from s0_storia import G_TRACCIA
from s3_brd import PANNELLO, RIS

PIANI = [("La città che si organizza da sola", "Punto 1"), ("La partita vera, nodo per nodo", "Punto 1"),
         ("Tre modi di decidere", "Punto 1"), ("Chi conta di più?", "Punto 2"),
         ("Le guardie vanno a fare spese", "Punto 3")]


class Cornice(Puntata):
    def piano(self, k, stato):
        """Il piano k (da 1) dello stack; stato: 'fatto', 'ora' oppure 'dopo'."""
        nome, punto = PIANI[k - 1]
        bordo, testo = {"fatto": (VERDE, BIANCO), "ora": (GIALLO, GIALLO), "dopo": ("#3A4356", GRIGIO)}[stato]
        y = -1.95 + 0.98 * (k - 1)
        r = RoundedRectangle(corner_radius=0.14, width=9.6, height=0.84, stroke_color=bordo, stroke_width=5 if stato == "ora" else 2.5,
                             fill_color="#17352D" if stato == "fatto" else PANNELLO, fill_opacity=1).move_to([0, y, 0])
        g = VGroup(r, T(str(k), 28, bordo if stato != "dopo" else GRIGIO, weight="BOLD").move_to([-4.4, y, 0]),
                   T(nome, 25, testo, weight="BOLD" if stato == "ora" else "NORMAL").move_to([-3.95, y, 0], LEFT),
                   T(punto, 19, GRIGIO).move_to([3.95, y, 0], RIGHT))
        if stato == "fatto":
            g.add(T("✓", 28, VERDE, weight="BOLD").move_to([4.4, y, 0]))
        return g

    def pila(self, titolo, fatti, ora=None):
        """Mostra lo stack con i primi `fatti` piani completati e il piano `ora` acceso."""
        self.titolo_pila = T(titolo, 32, weight="BOLD").move_to([0, 3.35, 0])
        self.piani = {k: self.piano(k, "fatto" if k <= fatti else "ora" if k == ora else "dopo") for k in range(1, 6)}
        self.play(FadeIn(self.titolo_pila), *[FadeIn(p) for p in self.piani.values()], run_time=0.7)

    def cambia(self, k, stato):
        nuovo = self.piano(k, stato)
        self.play(FadeOut(self.piani[k]), FadeIn(nuovo), run_time=0.6)
        self.piani[k] = nuovo

    def pagina(self, titolo, voci, col=GIALLO):
        """Una pagina a punti: ogni punto appare con la frase che lo spiega."""
        self.pulisci()
        self.play(FadeIn(T(titolo, 34, weight="BOLD").move_to([0, 3.2, 0])), run_time=0.5)
        passo = min(1.35, 5.0 / len(voci))
        for k, (punto, *frasi) in enumerate(voci):
            y = 1.9 - passo * k
            n = VGroup(Circle(0.3, stroke_width=0, fill_color=col, fill_opacity=1), T(str(k + 1), 24, "#10151F", weight="BOLD")).move_to([-5.9, y, 0])
            t = T(punto, 28, weight="BOLD").move_to([-5.3, y, 0], LEFT)
            assert t.get_right()[0] < 6.9, punto
            self.play(FadeIn(n), FadeIn(t, shift=RIGHT * 0.2), run_time=0.5)
            for f in frasi:
                self.narra(f)

    def imparato(self, voci):
        self.pagina("Che cosa abbiamo imparato", voci, VERDE)
        self.pulisci()

    def chiede(self, *gruppi, dopo=()):
        """Che cosa chiede la traccia: la frase vera e, sotto, la stessa cosa detta con la città."""
        for g in gruppi:
            self.pulisci()
            self.play(FadeIn(T("Che cosa chiede la traccia", 34, weight="BOLD").move_to([0, 3.3, 0])), run_time=0.5)
            y, size, colonne = (1.7, 31, 56) if len(g) == 1 else (2.6, 27, 64)  # una richiesta sola: più grande
            for s in g:
                frase, storia, *_ = CONSEGNE[s]
                citazione = T("\n".join(wrap(f"“{frase}”", colonne)), size, GIALLO, line_spacing=0.8).move_to([-5.6, y, 0], UP + LEFT)
                sotto = T("\n".join(wrap("→ " + storia, colonne)), size, line_spacing=0.8).next_to(citazione, DOWN, buff=0.2, aligned_edge=LEFT)
                assert citazione.get_right()[0] < 6.9 and sotto.get_right()[0] < 6.9 and sotto.get_bottom()[1] > -2.8, s
                if s != "P":
                    self.play(FadeIn(T(s, size + 2, BLU, weight="BOLD").move_to([-6.8, citazione.get_top()[1], 0], UP + LEFT)), run_time=0.2)
                self.play(FadeIn(citazione), run_time=0.5)
                self.wait(max(1.8, len(frase) / 20))
                self.play(FadeIn(sotto, shift=RIGHT * 0.2), run_time=0.4)
                self.wait(max(1.8, len(storia) / 17))
                y = sotto.get_bottom()[1] - 0.5
            self.wait(0.6)
        for f in dopo:
            self.narra(f)

    def risposte(self, *sigle):
        """Le stesse richieste con la spunta e che cosa abbiamo fatto."""
        self.play(FadeIn(T("La traccia chiedeva, noi abbiamo risposto", 34, weight="BOLD").move_to([0, 3.3, 0])), run_time=0.5)
        passo = min(1.5, 6.2 / len(sigle))
        for k, s in enumerate(sigle):
            _, _, breve, fatto = CONSEGNE[s]
            y = 2.3 - passo * k
            testa = VGroup(T("✓", 28, VERDE, weight="BOLD"), T(breve if s == "P" else f"{s}  {breve}", 23, GIALLO)).arrange(RIGHT, buff=0.25).move_to([-6.7, y, 0], LEFT)
            risposta = T("\n".join(wrap(fatto, 50)), 23, line_spacing=0.8).move_to([-0.6, y, 0], LEFT)
            assert testa.get_right()[0] < -0.8 and risposta.get_right()[0] < 6.9, s
            self.play(FadeIn(testa), run_time=0.4)
            self.play(FadeIn(risposta, shift=RIGHT * 0.2), run_time=0.4)
            self.wait(max(1.8, len(fatto) / 17))
        self.wait(1)
        self.pulisci()

    def passaggio(self, fatto, frase, *domanda):
        """Chiude il piano appena costruito e accende il successivo."""
        self.pila("Lo stack del progetto", fatto - 1, fatto)
        self.cambia(fatto, "fatto")
        self.narra(frase)
        self.cambia(fatto + 1, "ora")
        for d in domanda:
            self.narra(d, 0.5)
        self.pulisci()


class Intro1(Cornice):
    def construct(self):
        self.titolo("Il progetto AGT in cinque video", "Da guardare in ordine: ognuno si appoggia al precedente")
        t = T("Come si sorveglia una rete senza sprecare guardie?", 36, GIALLO, weight="BOLD").move_to([0, 0.6, 0])
        self.play(FadeIn(t))
        self.narra("Tutto il progetto risponde a questa domanda. Lo facciamo un piano alla volta.")
        self.pulisci()
        self.play(FadeIn(T("Lo stack del progetto", 32, weight="BOLD").move_to([0, 3.35, 0])))
        for k, frase in enumerate((
                "Si parte da una piccola città. Qui si capisce il problema, senza dover sapere niente prima.",
                "Poi la stessa partita sulla rete vera della traccia, controllando ogni passaggio.",
                "Il terzo video chiede: e se i posti ragionassero in un altro modo?",
                "Nel quarto la città lavora in squadra, e si misura quanto vale ogni posto.",
                "Nell'ultimo le guardie comprano l'attrezzatura, e il progetto è completo."), 1):
            self.play(FadeIn(self.piano(k, "ora" if k == 1 else "dopo"), shift=DOWN * 0.3), run_time=0.5)
            self.narra(frase)
        self.chiede(["P"], ["S1", "S2"], dopo=[
            "In giallo le parole della traccia, sotto la stessa cosa con la città. Se una parola è difficile, niente paura.",
            "Prima vediamo l'idea. Le parole dell'esame si spiegano dopo, una per una.",
            "S1 e S2 sono le sigle della nostra tabella dei compiti. Le ritrovi in alto, durante il video."])
        self.pagina("In questo video", [
            ("Il problema", "Prima vediamo che cosa vuol dire sorvegliare bene una città."),
            ("Due regole, e nessuno che comanda", "Poi lasciamo che ogni posto decida da solo, pensando soltanto alla propria spesa."),
            ("Come va a finire", "E scopriamo se una città di egoisti riesce a organizzarsi da sola.")])
        self.pulisci()


class Fine1(Cornice):
    def construct(self):
        self.imparato([
            ("Tutto illuminato, nessuna guardia di troppo", "È quello che chiede la traccia: un network security set che sia anche minimale."),
            ("Bastano due regole", "Mezza moneta per la guardia, una per ogni strada buia. Il resto lo fanno i conti di ognuno."),
            ("Se nessuno vuole cambiare, è un equilibrio", "E con queste regole gli equilibri sono proprio i set minimali che cercavamo."),
            ("Minimale non vuol dire minimo", "Nella cittadina ne bastavano tre, ma anche il gruppo da quattro non aveva guardie di troppo."),
        ])
        self.risposte("P", "S1", "S2")
        self.passaggio(1, "Il primo piano c'è: sappiamo qual è il problema, e perché la città si sistema da sola.",
                       "La rete della traccia però l'abbiamo vista di corsa. Funziona davvero, passo per passo?", "È quello che controlliamo nel video 2.")


class Intro2(Cornice):
    def construct(self):
        self.pila("Video 2 di 5", 1, 2)
        self.narra("Nel video 1 una piccola città si è organizzata da sola, senza che nessuno comandasse.")
        self.narra("Ora rifacciamo la partita sulla rete della traccia, 20 posti e 30 strade, senza saltare niente.")
        assert (len(G_TRACCIA), G_TRACCIA.size()) == (20, 30)
        self.chiede(["S3"], dopo=[
            "È la terza richiesta del punto 1. S1 e S2, il gioco e le sue regole, li abbiamo risolti nel video 1.",
            "Le richieste sono nella barra in basso: verde è già fatta, gialla è quella che stiamo risolvendo."])
        self.pulisci()
        self.play(FadeIn(T("Come leggere il disegno", 34, weight="BOLD").move_to([0, 3.2, 0])))
        self.narra("Qui non ci sono più le casette: si usano i simboli dell'esame. Ecco la traduzione.")
        simboli = [
            (Circle(0.24, stroke_width=0, fill_color=ROSSO, fill_opacity=1), "un posto con la guardia", "Un cerchio rosso è un posto con la guardia: si dice che è «nel set»."),
            (Circle(0.24, stroke_width=0, fill_color=BIANCO, fill_opacity=1), "un posto senza guardia", "Un cerchio bianco è un posto senza guardia: è «fuori»."),
            (DashedLine([-0.6, 0, 0], [0.6, 0, 0], color=GIALLO, stroke_width=5), "una strada buia", "La linea gialla tratteggiata è una strada buia: un «arco scoperto»."),
            (Line([-0.6, 0, 0], [0.6, 0, 0], color=VERDE, stroke_width=5), "una strada illuminata", "La linea verde è una strada illuminata: un «arco sicuro»."),
            (T("−0.5", 30, weight="BOLD"), "pago mezza moneta", "E i costi si scrivono con il meno davanti: −0.5 vuol dire che pago mezza moneta. È il payoff."),
        ]
        for k, (s, testo, frase) in enumerate(simboli):
            y = 2.0 - 0.95 * k
            self.play(FadeIn(s.move_to([-3.2, y, 0])), FadeIn(T(testo, 28).move_to([-1.8, y, 0], LEFT)), run_time=0.5)
            self.narra(frase)
        self.pulisci()

        vuoto = {i: 0 for i in G_TRACCIA}
        assert (st.C, st.ALFA, st.potenziale(G_TRACCIA, vuoto)) == (0.5, 1.0, -30.0)
        self.play(FadeIn(T("Un numero nuovo: il potenziale Φ", 34, weight="BOLD").move_to([0, 3.2, 0])))
        self.narra("A destra troverai un numero nuovo, il potenziale. È un contatore per tutta la città.")
        r1 = VGroup(T("−0.5", 34, ROSSO, weight="BOLD"), T("per ogni guardia", 28)).arrange(RIGHT, buff=0.5).move_to([-3.6, 1.8, 0], LEFT)
        r2 = VGroup(T("−1", 34, GIALLO, weight="BOLD"), T("per ogni strada buia", 28)).arrange(RIGHT, buff=0.5).move_to([-3.6, 0.9, 0], LEFT)
        self.play(FadeIn(r1), FadeIn(r2))
        self.narra("Si toglie mezzo punto per ogni guardia, e un punto per ogni strada buia.")
        self.play(FadeIn(T("All'inizio: 0 guardie, 30 strade buie  →  Φ = −30", 28, BLU, weight="BOLD").move_to([0, -0.4, 0])))
        self.narra("All'inizio non ci sono guardie e le strade buie sono 30: il contatore segna −30.")
        # una mossa vera: il primo nodo che entra guadagna quanto sale il potenziale
        i = 5
        dopo = {**vuoto, i: 1}
        su = st.potenziale(G_TRACCIA, dopo) - st.potenziale(G_TRACCIA, vuoto)
        assert su == st.payoff(G_TRACCIA, dopo, i) - st.payoff(G_TRACCIA, vuoto, i) == 2.5
        self.play(FadeIn(T("Il nodo 5 mette la guardia: −0.5 + 3  →  Φ = −27.5", 28, BLU, weight="BOLD").move_to([0, -1.3, 0])))
        self.narra("Se il nodo 5 mette la guardia, si perde mezzo punto ma si accendono tre strade: Φ sale di 2.5.")
        self.narra("E 2.5 è anche quello che risparmia il nodo 5. Succede sempre: chi risparmia fa salire Φ della stessa cifra.", 0.5)
        self.pagina("In questo video", [
            ("La partita, un nodo alla volta", "Guarda il pannello a sinistra: fa il conto di chi sta decidendo."),
            ("Prima prova: nessuno vuole cambiare", "Alla fine lo chiediamo a tutti e 20 i nodi."),
            ("Seconda prova: nessuna guardia di troppo", "E proviamo a togliere le guardie, una per una.")])
        self.pulisci()
        self.titolo("La partita vera, nodo per nodo", "Punto 1: la Best Response Dynamics sulla rete della traccia")


class Fine2(Cornice):
    def construct(self):
        assert RIS.iterazioni == 2 and len(RIS.insieme) == 13 and RIS.convergenza and is_minimal(G_TRACCIA, RIS.insieme)
        self.imparato([
            ("Bastano due giri di decisioni", "Da 0 a 15 guardie, poi a 13. Un terzo giro serve solo a controllare che nessuno cambi più."),
            ("È un equilibrio", "Nessuno dei 20 nodi spende meno cambiando idea da solo."),
            ("È un set minimale", "Tolta una guardia qualsiasi delle 13, almeno una strada torna buia."),
            ("Φ sale a ogni mossa, quindi ci si ferma", "Le disposizioni possibili sono tante, ma non infinite: un numero che sale sempre prima o poi si ferma.",
             "Per questo un equilibrio esiste su qualsiasi rete, non solo su questa."),
        ])
        self.risposte("S3")
        self.passaggio(2, "Secondo piano costruito: la storia regge anche sulla rete vera.",
                       "Finora però tutti ragionavano allo stesso modo: «che cosa fanno i vicini adesso?»", "E se ragionassero diversamente, arriverebbero allo stesso punto? Lo vediamo nel video 3.")


class Intro3(Cornice):
    def construct(self):
        self.pila("Video 3 di 5", 2, 3)
        self.narra("Sappiamo che la città si organizza da sola, e l'abbiamo controllato sulla rete della traccia.")
        self.narra("Ma le persone non ragionano tutte uguale. Con questo video si chiude il punto 1.")
        self.chiede(["S4"], dopo=["È l'ultima richiesta del punto 1."])
        self.pagina("In questo video", [
            ("Guardare adesso", "Il primo modo lo conosci già: a turno, si risponde a quello che fanno i vicini."),
            ("Tenere un quaderno", "Il secondo impara dal passato: conta quello che i vicini hanno fatto finora."),
            ("Seguire il rimpianto", "Il terzo impara dai propri errori: «quanto avrei risparmiato facendo l'altra cosa?»"),
            ("La gara", "Alla fine li confrontiamo: chi è più veloce, e chi usa meno guardie?")])
        self.pulisci()


class Fine3(Cornice):
    def construct(self):
        righe = {(r["grafo"].split()[0], r["algoritmo"]): r for r in tabella("strategico_confronto.csv")}
        dim = [float(righe["Assignment", a]["dim_media"]) for a in ("BRD", "Fictitious Play", "Regret Matching")]
        assert max(dim) - min(dim) < 0.5
        self.imparato([
            ("Tre teste, stesso traguardo", "Tutte le 240 partite di prova sono finite in un equilibrio, senza guardie di troppo."),
            ("Muoversi tutti insieme è un guaio", "Senza la moneta che ogni tanto tiene fermo qualcuno, la cittadina oscillava senza fermarsi."),
            ("Guardare adesso è il modo più veloce", "Sulla rete della traccia bastano circa 2 giri, contro 16 e 103."),
            ("Pensarci di più può far risparmiare", "Dove ci sono pochi grandi incroci si passa da circa 50 a 45 guardie. Sulla rete della traccia cambia poco."),
        ])
        self.risposte("S1", "S2", "S3", "S4")
        self.passaggio(3, "Terzo piano costruito, e il punto 1 è completo: ognuno per sé, e funziona.",
                       "Ma se invece la città decidesse insieme? Da quali posti converrebbe cominciare?", "Nel video 4 torna il sindaco, e si passa al punto 2.")


class Intro4(Cornice):
    def construct(self):
        self.pila("Video 4 di 5", 3, 4)
        self.narra("Nei primi tre video ognuno pensava a sé. Adesso cambia il punto di vista: si gioca in squadra.")
        self.narra("Il problema è lo stesso: tutto illuminato, nessuna guardia di troppo. Cambia come ci si arriva.")
        self.chiede(["C1", "C2"], ["C3", "C4"], ["C5", "C6"], dopo=["Sono sei richieste, ma è una storia sola: un voto al gruppo, il merito di ognuno, le guardie."])
        self.pagina("In questo video", [
            ("Un giudice per ogni gruppo", "Prima serve qualcuno che dica quanto è buono un gruppo di guardie."),
            ("Il merito di ognuno", "Poi dividiamo quel voto in modo equo: quanto è merito di ciascun posto?"),
            ("Dal merito alle guardie", "Infine usiamo la classifica per scegliere le guardie, e la confrontiamo con il punto 1.")])
        self.pulisci()


class Fine4(Cornice):
    def construct(self):
        self.imparato([
            ("Il giudice dice quanto siamo vicini", "Può dire solo sì o no, oppure contare le strade illuminate o i posti al sicuro."),
            ("Il merito è una media", "Si calcola su tutti gli ordini di arrivo, così non conta la fortuna di entrare per primi."),
            ("Una scorciatoia, oppure un sondaggio", "Se il voto si spezza in tante piccole parti c'è una formula veloce. Altrimenti si pescano ordini a caso."),
            ("La classifica serve se i posti sono diversi", "Con pochi grandi incroci fa risparmiare guardie. Se tutti hanno le stesse strade, non aiuta."),
        ])
        dim = {r["metodo"]: r["dim_media"] for r in tabella("coalizionale_confronto.csv") if r["grafo"].startswith("Barabási")}
        assert [float(next(v for m, v in dim.items() if m.startswith(x))) for x in ("Shapley v_archi", "BRD")] == [45, 50.45]
        self.risposte("C1", "C2", "C3", "C4", "C5", "C6")
        self.passaggio(4, "Quarto piano costruito: due strade diverse, e tutte e due portano a un set minimale.",
                       "Adesso le guardie ci sono. Ma a mani vuote non possono lavorare...", "Nel video 5 vanno a comprare l'attrezzatura: è il punto 3, l'ultimo.")


class Intro5(Cornice):
    def construct(self):
        self.pila("Video 5 di 5", 4, 5)
        self.narra("Sappiamo scegliere le guardie in due modi: ognuno per sé, oppure con la classifica di merito.")
        self.narra("Resta l'ultima domanda della traccia: dove si rifornisce ciascuna guardia?")
        self.chiede(["M1", "M2"], ["M3"], ["M4", "M5"], dopo=["Quindi: prima i voti, poi la somma più alta. Una volta con i magazzini pieni, una con pochi pezzi."])
        self.pagina("In questo video", [
            ("Soldi, prezzi, qualità", "Prima diamo un voto a ogni acquisto: quanto è contento chi compra?"),
            ("Magazzini pieni", "Poi il caso facile: ce n'è per tutti."),
            ("Magazzini quasi vuoti", "E infine quello difficile: i pezzi non bastano, e bisogna decidere a chi vanno.")])
        self.pulisci()


class Fine5(Cornice):
    def construct(self):
        r = next(x for x in tabella("matching_confronto.csv") if x["grafo"].startswith("Assignment"))
        assert 90 <= float(r["greedy_su_ottimo_%"]) < 91 and float(r["budget_medio_esclusi_capacita"]) < float(r["budget_medio_abbinati"])
        self.imparato([
            ("Se ce n'è per tutti, ognuno sceglie da sé", "Nessuno toglie niente agli altri, quindi la scelta migliore per ognuno è la migliore per tutti."),
            ("Se i pezzi sono pochi, conviene decidere insieme", "«Chi prima arriva» si ferma in media a circa il 90% del risultato migliore."),
            ("Il totale più alto non è sempre il più giusto", "Chi resta senza attrezzatura è, in media, chi aveva meno soldi."),
        ])
        self.risposte("M1", "M2", "M3", "M4", "M5")
        self.pila("Lo stack del progetto", 4, 5)
        self.cambia(5, "fatto")
        self.narra("E con questo lo stack è completo. Rivediamolo tutto, dal basso.")
        self.narra("Video 1, 2 e 3: ognuno pensa a sé, e la città si organizza da sola. È un equilibrio di Nash.")
        self.narra("Video 4: la squadra misura il merito di ognuno, e chiama chi conta di più. È lo Shapley value.")
        self.narra("Video 5: le guardie comprano, cercando il totale migliore per tutti. È il social welfare.")
        self.narra("Strade illuminate, nessuna guardia di troppo, spesa fatta. La città può dormire tranquilla.", 1.5)
        self.pulisci()
