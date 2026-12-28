"""Video di ripasso, episodio 0: la storia della città che si organizza da sola.

Spiega da zero il problema e il punto 1 con la metafora di traccia-metafora.tex
(incroci, strade, guardie). Una sola idea per volta; i termini dell'esame
arrivano solo alla fine. Anche qui le mosse vengono dalla vera
best_response_dynamics e gli assert controllano ciò che il testo afferma.
Scene: Storia1 = il problema, Storia2 = il gioco, Storia3 = le parole dell'esame.
"""
import networkx as nx
from manim import (DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, Line, Rectangle,
                   RoundedRectangle, Scene, Sector, Square, Triangle, VGroup)

from s3_brd import (BIANCO, BLU, FONT, GIALLO, GRIGIO, PANNELLO, POS_TRACCIA, RIS, ROSSO,  # noqa: F401
                    SFONDO, T, VERDE, archi_scoperti, is_minimal, is_security_set, st)
from s3_brd import G as G_TRACCIA
from src.grafi import nodi_superflui
from consegne import CONSEGNE

BUIO = "#3A4356"
POSTI = {  # posizione, colore della casa, nome con l'articolo
    "Mulino": ((-5.5, 2.35), "#B08968", "il Mulino"), "Piazza": ((-2.3, 0.75), "#C77DFF", "la Piazza"),
    "Ponte": ((0.9, 2.35), "#6CA8FF", "il Ponte"), "Forno": ((-5.5, -1.35), "#E07A5F", "il Forno"),
    "Scuola": ((-2.1, -1.75), "#81B29A", "la Scuola"), "Porto": ((1.3, -0.9), "#5BC0BE", "il Porto"),
}
CITTA = nx.Graph([("Mulino", "Piazza"), ("Piazza", "Ponte"), ("Piazza", "Forno"), ("Piazza", "Scuola"),
                  ("Mulino", "Forno"), ("Ponte", "Porto"), ("Scuola", "Porto")])
SEED = 6  # una partita breve in cui la prima guardia diventa superflua


def art(n, maiuscola=False):
    a = POSTI[n][2]
    return a[0].upper() + a[1:] if maiuscola else a


def omino(scala=1.0):
    """Una guardia con la lanterna accesa."""
    return VGroup(
        Circle(0.42, stroke_width=0, fill_color=GIALLO, fill_opacity=0.18).move_to([0.2, 0, 0]),
        RoundedRectangle(corner_radius=0.08, width=0.26, height=0.36, stroke_width=0, fill_color="#2F5DA8", fill_opacity=1).move_to([0, -0.12, 0]),
        Circle(0.12, stroke_width=0, fill_color="#F2C9A1", fill_opacity=1).move_to([0, 0.17, 0]),
        Rectangle(width=0.28, height=0.07, stroke_width=0, fill_color="#1B3B73", fill_opacity=1).move_to([0, 0.27, 0]),
        Circle(0.09, stroke_width=0, fill_color=GIALLO, fill_opacity=1).move_to([0.24, -0.05, 0]),
    ).scale(scala)


def monete(k):
    """k monete, dove mezza moneta è un semicerchio; 0 = gratis."""
    if k == 0:
        return T("gratis", 24, VERDE, weight="BOLD")
    g = VGroup(*[Circle(0.2, color="#B8860B", stroke_width=3, fill_color=GIALLO, fill_opacity=1) for _ in range(int(k))])
    if k % 1:
        g.add(Sector(radius=0.2, angle=3.1416, start_angle=1.5708, stroke_color="#B8860B", stroke_width=3, fill_color=GIALLO, fill_opacity=1))
    return g.arrange(RIGHT, buff=0.1)


class Racconto(Scene):
    dx = 0.0  # spostamento orizzontale della città

    def narra(self, testo, extra=0.0):
        """Mostra una frase e aspetta il tempo di leggerla."""
        if getattr(self, "frase", None):
            self.remove(self.frase)
        if len(testo) > 62:  # due righe di lunghezza simile
            meta = min((i for i, c in enumerate(testo) if c == " "), key=lambda i: abs(i - len(testo) / 2))
            testo = testo[:meta] + "\n" + testo[meta + 1:]
        self.frase = T(testo, 27, line_spacing=0.8).move_to([0, -3.3, 0])
        assert self.frase.width < 13.6, testo
        self.play(FadeIn(self.frase, shift=UP * 0.1), run_time=0.4)
        self.wait(max(1.8, len(testo) / 17) + extra)

    def consegna(self, sigla, testo=None, subito=False):
        """Etichetta in alto a sinistra: la richiesta della traccia che si sta risolvendo adesso."""
        vecchia = getattr(self, "et", None)
        self.et = VGroup(T("LA TRACCIA CHIEDE", 15, GRIGIO, weight="BOLD"), *([] if sigla == "P" else [T(sigla, 18, GIALLO, weight="BOLD")]),
                         T(testo or CONSEGNE[sigla][2], 18, GIALLO)).arrange(RIGHT, buff=0.18).move_to([-6.9, 3.8, 0], LEFT)
        if vecchia:
            self.play(FadeOut(vecchia), run_time=0.2)
        if subito:
            self.add(self.et)
        else:
            self.play(FadeIn(self.et, shift=RIGHT * 0.3), run_time=0.5)

    def citta(self, S=(), nomi=True):
        self.S = set()
        self.casa, self.guardia, self.luce, self.strada = {}, {}, {}, {}
        for u, v in CITTA.edges:
            self.strada[frozenset((u, v))] = Line(self.pt(u), self.pt(v), color=BUIO, stroke_width=13).set_z_index(-3)
        for n, (_, col, _) in POSTI.items():
            muro = Square(0.62, stroke_width=0, fill_color=col, fill_opacity=1)
            tetto = Triangle(stroke_width=0, fill_color="#8C3B3B", fill_opacity=1).stretch_to_fit_width(0.86).stretch_to_fit_height(0.36).next_to(muro, UP, buff=0)
            porta = Rectangle(width=0.16, height=0.28, stroke_width=0, fill_color="#3B2A20", fill_opacity=1).align_to(muro, DOWN)
            nome = T(n, 20, weight="BOLD").next_to(muro, DOWN, buff=0.12)
            fondo = Rectangle(width=nome.width + 0.16, height=0.34, stroke_width=0, fill_color=SFONDO, fill_opacity=0.9).move_to(nome)
            self.casa[n] = VGroup(muro, tetto, porta, fondo, nome).shift(self.pt(n))
        for n in S:
            self.metti(n, subito=True)

    def pt(self, n):
        x, y = POSTI[n][0]
        return [x + self.dx, y, 0]

    def metti(self, n, subito=False, durata=0.9):
        """Arriva la guardia: si illuminano le strade che partono da lì."""
        self.S.add(n)
        self.guardia[n] = omino(1.25).move_to(self.pt(n)).shift([0.75, -0.02, 0]).set_z_index(3)
        nuove = []
        for v in CITTA.neighbors(n):
            e = frozenset((n, v))
            if e not in self.luce:
                self.luce[e] = Line(self.pt(n), self.pt(v), color=GIALLO, stroke_width=9).set_z_index(-2)
                nuove.append(self.luce[e])
        if subito:
            self.add(self.guardia[n], *nuove)
            return
        self.play(FadeIn(self.guardia[n], shift=RIGHT * 0.4), run_time=0.4)
        if nuove:
            self.play(*[Create(x) for x in nuove], run_time=durata)

    def togli(self, n):
        """La guardia va a casa; restituisce le strade che tornano buie."""
        self.S.discard(n)
        buie = archi_scoperti(CITTA, self.S)
        spente = [self.luce.pop(frozenset(e)) for e in buie if frozenset(e) in self.luce]
        self.play(FadeOut(self.guardia.pop(n), shift=LEFT * 0.4), *[FadeOut(x) for x in spente], run_time=0.7)
        return spente

    def mostra_citta(self):
        self.add(*self.strada.values(), *self.casa.values())

    def cerchio(self, n, col=BLU):
        return Circle(0.78, color=col, stroke_width=6).move_to(self.pt(n)).set_z_index(2)

    def cartello(self, titolo):
        """Riquadro a destra, vuoto con il suo titolo."""
        r = RoundedRectangle(corner_radius=0.2, width=4.2, height=5.6, stroke_width=0, fill_color=PANNELLO, fill_opacity=1).move_to([4.85, 0.75, 0])
        return VGroup(r, T(titolo, 24, BLU, weight="BOLD").move_to([4.85, 3.1, 0]))


class Storia1(Racconto):
    """Il problema: tutte le strade illuminate, nessuna guardia sprecata."""
    dx = 2.1  # qui non c'è il cartello a destra: città al centro

    def construct(self):
        t = VGroup(T("La città che si organizza da sola", 48, weight="BOLD"),
                   T("Il progetto AGT raccontato dall'inizio", 26, GRIGIO)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(t))
        self.wait(2)
        self.play(FadeOut(t))
        self.consegna("P")
        self.citta()
        self.play(*[FadeIn(c, shift=DOWN * 0.2) for c in self.casa.values()])
        self.narra("C'era una volta una piccola città: sei posti in tutto.")
        self.play(*[Create(s) for s in self.strada.values()], run_time=1.2)
        self.narra("Li collegano sette strade. Di notte sono tutte al buio, e nessuno si fida a uscire.")
        self.narra("La città può assumere delle guardie con la lanterna. Ne mandiamo una in Piazza.")
        self.metti("Piazza", durata=1.5)
        self.narra("Una guardia fa luce su tutte le strade che partono dal suo posto. Qui sono quattro.")
        assert CITTA.degree("Piazza") == 4
        tre = [self.strada[frozenset(e)].copy().set_color(ROSSO) for e in archi_scoperti(CITTA, self.S)]
        assert len(tre) == 3
        self.play(*[FadeIn(x) for x in tre])
        self.narra("Ma tre strade restano buie. L'obiettivo è che non ne resti nemmeno una.")
        self.play(*[FadeOut(x) for x in tre])
        self.narra("La soluzione più facile? Una guardia dappertutto.")
        for n in POSTI:
            if n not in self.S:
                self.metti(n, durata=0.35)
        assert is_security_set(CITTA, self.S)
        self.narra("Tutto illuminato! Ma le guardie si pagano. Servono davvero tutte e sei?")
        for n, frase in (("Piazza", "Proviamo a mandare a casa quella della Piazza..."), ("Porto", "Proviamo con il Porto...")):
            assert n in nodi_superflui(CITTA, self.S)
            self.narra(frase)
            assert not self.togli(n)
            self.narra("Nessuna strada torna buia: ci pensano i vicini. Era una guardia di troppo.")
        self.narra("E il Mulino?")
        assert len(self.togli("Mulino")) == 1
        self.narra("Ahi: la strada tra Mulino e Piazza torna buia. Questa guardia serve, la richiamiamo.")
        self.metti("Mulino")
        assert is_minimal(CITTA, self.S) and len(self.S) == 4
        self.narra("Vale per tutte e quattro quelle rimaste: se ne togli una qualsiasi, si spegne una strada.")
        self.narra("Ecco cosa cerchiamo: tutte le strade illuminate e nessuna guardia di troppo.", 1)
        self.narra("Finora però abbiamo deciso noi, dall'alto. E se non ci fosse nessuno a comandare?", 1)


class Storia2(Racconto):
    """Il gioco: ognuno pensa a sé, e la città si sistema."""

    def pensiero(self, n, s):
        """Il conto che fa il posto n, con i costi presi dai payoff del codice."""
        si, no = (-st.payoff_azione(CITTA, s, n, a) + 0.0 for a in (1, 0))
        c = self.cartello(f"{art(n, True)} pensa...")
        righe = VGroup()
        for y, testo, costo in ((2.2, "Con la guardia pago", si), (0.85, "Senza guardia pago", no)):
            righe.add(T(testo, 21, GRIGIO).move_to([4.85, y, 0]), monete(costo).move_to([4.85, y - 0.5, 0]))
        return c, righe

    def verdetto(self, testo, col):
        return T(testo, 26, col, weight="BOLD", line_spacing=0.8).move_to([4.85, -1.0, 0])

    def construct(self):
        self.citta()
        self.mostra_citta()
        self.consegna("S1")
        self.narra("Ricominciamo: tutto buio, e il sindaco è in vacanza. Ogni posto decide per conto suo.")
        self.consegna("S2")
        c = self.cartello("Le regole")
        self.play(FadeIn(c))
        assert (st.C, st.ALFA) == (0.5, 1.0)
        r1 = VGroup(T("Tenere una guardia", 22), monete(0.5), T("mezza moneta", 19, GRIGIO)).arrange(DOWN, buff=0.18).move_to([4.85, 1.9, 0])
        self.play(FadeIn(r1))
        self.narra("Regola 1: chi tiene una guardia paga mezza moneta a notte.")
        r2 = VGroup(T("Ogni mia strada buia", 22), monete(1), T("una moneta di multa", 19, GRIGIO)).arrange(DOWN, buff=0.18).move_to([4.85, 0.0, 0])
        self.play(FadeIn(r2))
        self.narra("Regola 2: chi non ce l'ha paga una moneta di multa per ogni sua strada rimasta buia.", 0.5)
        self.narra("Nessuno pensa al bene della città: ognuno vuole solo spendere il meno possibile.", 0.5)
        self.play(FadeOut(c), FadeOut(r1), FadeOut(r2))

        # la vera partita, registrata turno per turno
        turni, vera = [], st.best_response
        def spia(G, s, i, c=st.C, alfa=st.ALFA):
            br = vera(G, s, i, c, alfa)
            turni.append((i, s[i], br, dict(s)))
            return br
        st.best_response = spia
        try:
            ris = st.best_response_dynamics(CITTA, seed=SEED)
        finally:
            st.best_response = vera
        assert [t[0] for t in turni[:6]] == ["Ponte", "Porto", "Piazza", "Forno", "Mulino", "Scuola"]
        testi = {
            "Ponte": ("Comincia il Ponte. Ha due strade buie: due monete di multa, contro mezza moneta.", "Gli conviene la guardia. Non lo fa per gli altri: lo fa per risparmiare."),
            "Porto": ("Tocca al Porto. La strada verso il Ponte è già illuminata, l'altra no.", "Una moneta contro mezza: guardia anche qui."),
            "Piazza": ("La Piazza ha quattro strade, e solo una è illuminata.", "Tre monete di multa! La guardia conviene eccome."),
            "Forno": ("Al Forno manca la luce solo verso il Mulino.", "Basta una strada buia, e la guardia conviene."),
            "Mulino": ("Il Mulino si guarda intorno: le sue strade sono già tutte illuminate.", "Senza guardia non paga niente. Perché assumerne una?"),
            "Scuola": ("Anche per la Scuola hanno già pensato i vicini.", "Niente guardia nemmeno qui."),
        }
        for n, prima, br, s in turni[:6]:
            c, righe = self.pensiero(n, s)
            a = self.cerchio(n)
            self.play(Create(a), FadeIn(c), run_time=0.4)
            self.play(FadeIn(righe), run_time=0.4)
            self.narra(testi[n][0])
            v = self.verdetto("Metto la guardia!" if br else "Ne faccio a meno.", GIALLO if br else VERDE)
            self.play(FadeIn(v), run_time=0.3)
            if br:
                self.metti(n)
            self.narra(testi[n][1])
            self.play(*[FadeOut(x) for x in (a, c, righe, v)], run_time=0.3)
        assert is_security_set(CITTA, self.S)
        self.narra("Tutte le strade sono illuminate, e nessuno l'ha ordinato!")
        cambi = [t for t in turni[6:] if t[1] != t[2]]
        assert [t[0] for t in cambi] == ["Ponte"] and cambi[0][2] == 0
        self.narra("La notte dopo tutti rifanno i conti. E il Ponte, che era partito per primo...")
        n, _, _, s = cambi[0]
        c, righe = self.pensiero(n, s)
        a = self.cerchio(n)
        self.play(Create(a), FadeIn(c), FadeIn(righe), run_time=0.5)
        self.narra("...scopre che ormai Piazza e Porto illuminano le sue strade. Sta pagando per niente!")
        v = self.verdetto("La mando a casa.", GIALLO)
        self.play(FadeIn(v), run_time=0.3)
        assert not self.togli(n)
        self.narra("La guardia torna a casa, e nessuna strada si spegne.")
        self.play(*[FadeOut(x) for x in (a, c, righe, v)], run_time=0.3)

        assert ris.convergenza and set(ris.insieme) == self.S and is_minimal(CITTA, self.S)
        self.narra("E adesso? Chiediamo a tutti: «se cambi idea solo tu, spendi meno?»")
        c = self.cartello("Se cambio idea...")
        self.play(FadeIn(c), run_time=0.3)
        for k, n in enumerate(POSTI):
            ora, altro = (-st.payoff_azione(CITTA, ris.profilo, n, x) + 0.0 for x in (ris.profilo[n], 1 - ris.profilo[n]))
            assert altro > ora
            a = self.cerchio(n, VERDE)
            y = 2.35 - 0.62 * k
            riga = VGroup(T(n, 21).move_to([3.0, y, 0], LEFT), T("spendo di più", 21, VERDE).move_to([6.75, y, 0], RIGHT))
            self.play(Create(a), FadeIn(riga), run_time=0.35)
            self.wait(0.6)
        self.narra("Nessuno ha motivo di cambiare. La città si è fermata da sola.")
        self.narra("Tre guardie, tutte le strade illuminate, nessuna di troppo. E nessuno comandava.", 1)
        assert len(self.S) == 3
        self.narra("Prima, decidendo noi, ne erano rimaste quattro. Nemmeno lì ce n'era una di troppo.")
        self.narra("«Nessuna di troppo» non vuol dire «il minor numero possibile». La traccia chiede solo la prima cosa.", 1)


class Storia3(Racconto):
    """Dalle parole della storia a quelle dell'esame, e dalla cittadina al grafo vero."""

    def construct(self):
        self.consegna("S1")
        t = T("La stessa storia, con le parole dell'esame", 34, weight="BOLD").move_to([0, 3.22, 0])
        self.play(FadeIn(t))
        voci = [
            ("un posto", "nodo, cioè un giocatore", "Ogni posto della città è un nodo del grafo, e nel gioco è un giocatore."),
            ("una strada", "arco", "Ogni strada è un arco: collega due nodi."),
            ("tutte le strade illuminate", "network security set", "Le guardie che illuminano tutto formano un network security set."),
            ("nessuna guardia di troppo", "set minimale", "Se nessuna è di troppo, il set si dice minimale."),
            ("quanto pago, con il meno davanti", "payoff", "Quello che ognuno paga, con il segno meno, è il suo payoff."),
            ("ognuno rifà i conti a turno", "Best Response Dynamics", "Decidere a turno la mossa migliore si chiama Best Response Dynamics."),
            ("nessuno vuole cambiare idea", "Pure Nash Equilibrium", "E quando nessuno vuole cambiare da solo, siamo in un Pure Nash Equilibrium."),
        ]
        righe = []
        for k, (a, b, frase) in enumerate(voci):
            y = 2.5 - 0.75 * k
            riga = VGroup(T(a, 25, GIALLO).move_to([-0.6, y, 0], RIGHT), T("=", 25, GRIGIO).move_to([0, y, 0]),
                          T(b, 25, BLU, weight="BOLD").move_to([0.6, y, 0], LEFT))
            righe.append(riga)
            self.play(FadeIn(riga, shift=RIGHT * 0.2), run_time=0.5)
            self.narra(frase)
        self.narra("Il cuore del punto 1: gli equilibri sono proprio i set minimali. La città si ferma solo quando è tutto illuminato e nessuna guardia è di troppo.", 1.5)
        self.play(*[FadeOut(x) for x in (t, *righe, self.frase)])

        self.consegna("S3")
        # il grafo della traccia, disegnato come una città vista dall'alto
        P = {n: [(x - 2.37) * 1.5, (y + 2.605) * 1.45 + 0.75, 0] for n, (x, y) in POS_TRACCIA.items()}
        buie = {frozenset(e): Line(P[e[0]], P[e[1]], color=BUIO, stroke_width=8).set_z_index(-3) for e in G_TRACCIA.edges}
        punti = {n: Circle(0.17, stroke_color=GRIGIO, stroke_width=2, fill_color=SFONDO, fill_opacity=1).move_to(P[n]) for n in P}
        self.play(*[FadeIn(x) for x in (*buie.values(), *punti.values())])
        self.narra("La città della traccia è più grande: 20 posti e 30 strade. Ma la storia è la stessa.")
        assert (len(G_TRACCIA), G_TRACCIA.size()) == (20, 30) and RIS.iterazioni == 2
        luci, guardie = {}, {}
        frasi = ("Prima notte: ognuno fa i suoi conti, e compaiono {} guardie. Tutto illuminato.",
                 "Seconda notte: due si accorgono di essere di troppo. Ne restano {}.")
        for prima, dopo, frase in zip(RIS.storia, RIS.storia[1:], frasi):
            for n in sorted(dopo - prima):
                guardie[n] = omino(0.9).move_to(P[n]).set_z_index(3)
                nuove = []
                for v in G_TRACCIA.neighbors(n):
                    e = frozenset((n, v))
                    if e not in luci:
                        luci[e] = Line(P[n], P[v], color=GIALLO, stroke_width=6).set_z_index(-2)
                        nuove.append(Create(luci[e]))
                self.play(FadeIn(guardie[n]), *nuove, run_time=0.3)
            via = prima - dopo
            if via:
                assert len(via) == 2
                self.play(*[FadeOut(guardie.pop(n), shift=UP * 0.5) for n in via], run_time=1)
            assert is_security_set(G_TRACCIA, dopo)
            self.narra(frase.format(len(dopo)), 0.5)
        assert is_minimal(G_TRACCIA, RIS.insieme)
        self.narra("Terza notte: nessuno cambia più idea. La città ha trovato il suo equilibrio.", 1)
        self.play(*[FadeOut(x) for x in self.mobjects], run_time=1)
