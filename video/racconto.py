"""Pezzi comuni alle puntate a racconto: titolo, cartello, barre, dizionario."""
import csv
from pathlib import Path

from manim import DOWN, LEFT, RIGHT, Create, FadeIn, FadeOut, Line, Rectangle, VGroup

from s0_storia import (BIANCO, BLU, CITTA, GIALLO, GRIGIO, POSTI, ROSSO, VERDE, Racconto,  # noqa: F401
                       T, archi_scoperti, is_minimal, is_security_set, monete, omino, st)

RISULTATI = Path(__file__).resolve().parents[1] / "progetto" / "results"


def tabella(nome):
    """Righe di un CSV di progetto/results."""
    with open(RISULTATI / nome, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def it(x, d=1):
    """Numero con la virgola italiana, senza zeri inutili."""
    return f"{x + 0.0:.{d}f}".rstrip("0").rstrip(".").replace(".", ",").replace("-", "−") if d else str(round(x))


class Puntata(Racconto):
    def titolo(self, grande, piccolo):
        t = VGroup(T(grande, 48, weight="BOLD"), T(piccolo, 26, GRIGIO)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(t))
        self.wait(2)
        self.play(FadeOut(t))

    def quadro(self, titolo=None, *oggetti, subito=False):
        """Sostituisce il cartello a destra (senza titolo: lo toglie)."""
        vecchio, self.q = getattr(self, "q", None), None
        if titolo:
            self.q = VGroup(self.cartello(titolo), *oggetti)
            assert all(o.width < 4.1 for o in oggetti), titolo
        if subito:
            if vecchio:
                self.remove(vecchio)
            self.add(self.q)
            return
        if vecchio:
            self.play(FadeOut(vecchio), run_time=0.25)
        if self.q:
            self.play(FadeIn(self.q), run_time=0.4)

    def righe(self, coppie, y=2.35, passo=0.62, size=21):
        """Righe nome / valore per il cartello; ogni voce è (nome, valore, colore)."""
        g = []
        for k, (a, b, col) in enumerate(coppie):
            riga = VGroup(T(a, size).move_to([2.95, y - passo * k, 0], LEFT),
                          T(b, size, col, weight="BOLD").move_to([6.75, y - passo * k, 0], RIGHT))
            assert riga[0].get_right()[0] < riga[1].get_left()[0] - 0.05, (a, b)
            g.append(riga)
        return g

    def vai(self, S, durata=0.9):
        """Tutti cambiano insieme: guardie che arrivano e che vanno, strade che si accendono e si spengono."""
        S = set(S)
        entra, esce = S - self.S, self.S - S
        self.S = S
        anim = [FadeOut(self.guardia.pop(n), shift=LEFT * 0.4) for n in esce]
        buie = {frozenset(e) for e in archi_scoperti(CITTA, S)}
        anim += [FadeOut(self.luce.pop(e)) for e in list(self.luce) if e in buie]
        for n in sorted(entra):
            self.guardia[n] = omino(1.25).move_to(self.pt(n)).shift([0.75, -0.02, 0]).set_z_index(3)
            anim.append(FadeIn(self.guardia[n], shift=RIGHT * 0.4))
            for v in CITTA.neighbors(n):
                e = frozenset((n, v))
                if e not in self.luce:
                    self.luce[e] = Line(self.pt(n), self.pt(v), color=GIALLO, stroke_width=9).set_z_index(-2)
                    anim.append(Create(self.luce[e]))
        if anim:
            self.play(*anim, run_time=durata)

    def barre(self, titolo, voci, massimo, unita="", d=1):
        """Grafico a barre a tutto schermo; ogni voce è (nome, valore, colore). Lo restituisce."""
        if getattr(self, "frase", None):  # la frase di prima non deve restare sotto il grafico nuovo
            self.remove(self.frase)
            self.frase = None
        g = VGroup(T(titolo, 30, weight="BOLD").move_to([0, 3.2, 0]))
        self.play(FadeIn(g[0]))
        passo = min(1.15, 4.4 / len(voci))
        for k, (nome, val, col) in enumerate(voci):
            y = 1.9 - passo * k
            b = Rectangle(width=max(6.2 * val / massimo, 0.03), height=passo * 0.55, stroke_width=0, fill_color=col, fill_opacity=1)
            b.move_to([-1.6, y, 0], LEFT)
            n = T(nome, 23).move_to([-1.85, y, 0], RIGHT)
            assert n.get_left()[0] > -7, nome
            v = T(it(val, d) + unita, 25, col, weight="BOLD").next_to(b, RIGHT, buff=0.2)
            self.play(FadeIn(n), FadeIn(b, shift=RIGHT * 0.3), FadeIn(v), run_time=0.45)
            g.add(n, b, v)
        return g

    def dizionario(self, voci):
        """Le parole della storia tradotte in quelle dell'esame, una per volta."""
        t = T("La stessa storia, con le parole dell'esame", 34, weight="BOLD").move_to([0, 3.4, 0])
        self.play(FadeIn(t))
        righe = []
        for k, (a, b, frase) in enumerate(voci):
            y = 2.5 - 0.75 * k
            riga = VGroup(T(a, 25, GIALLO).move_to([-0.6, y, 0], RIGHT), T("=", 25, GRIGIO).move_to([0, y, 0]),
                          T(b, 25, BLU, weight="BOLD").move_to([0.6, y, 0], LEFT))
            assert riga.get_left()[0] > -7 and riga.get_right()[0] < 7, a
            righe.append(riga)
            self.play(FadeIn(riga, shift=RIGHT * 0.2), run_time=0.5)
            self.narra(frase)
        return VGroup(t, *righe)

    def zitto(self):
        """Toglie la frase, quando si passa a un altro soggetto."""
        if getattr(self, "frase", None):
            self.remove(self.frase)
        self.frase = None

    def pulisci(self):
        if self.mobjects:
            self.play(*[FadeOut(x) for x in self.mobjects], run_time=0.6)
        self.frase = self.q = self.et = None
