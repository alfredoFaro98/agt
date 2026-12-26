"""Video di ripasso, punto 3: assegnare le guardie ai vendor.

Istanza vera di genera_istanza (seed 101) sui tre posti con la guardia
trovati nella prima puntata; medie da progetto/results.
"""
import random

from manim import DOWN, Create, FadeIn, FadeOut, Line, Rectangle, Square, VGroup

from racconto import BIANCO, BLU, CITTA, GIALLO, GRIGIO, ROSSO, VERDE, Puntata, T, it, st, tabella
from s0_storia import SEED as SEED_CITTA
from src import matching as ma

CLIENTI = ["Piazza", "Porto", "Forno"]
assert set(CLIENTI) == set(st.best_response_dynamics(CITTA, seed=SEED_CITTA).insieme)
IST = ma.genera_istanza(CLIENTI, 3, seed=101)
NEGOZI = [("Bottega", "#81B29A"), ("Emporio", "#C77DFF"), ("Officina", "#F28F3B")]
Y = [2.35, 0.35, -1.65]
UNO = IST.con_capacita([1, 1, 1])
SEED_GREEDY = 0


def u(n, k):
    return ma.utility(IST.budget[n], IST.prezzo[k], IST.livello[k])


class Mercato(Puntata):
    def scena(self, scorte=False):
        """A sinistra i tre posti con il budget, a destra i tre negozi."""
        self.citta()
        self.fili, self.posti, self.neg = {}, {}, []
        for n, y in zip(CLIENTI, Y):
            casa = self.casa[n].shift([-4.6 - self.pt(n)[0], y - self.pt(n)[1], 0])
            self.posti[n] = VGroup(casa, T(f"{IST.budget[n]} monete", 21, GIALLO, weight="BOLD").move_to([-5.3, y, 0], [1, 0, 0]))
        for k, ((nome, col), y) in enumerate(zip(NEGOZI, Y)):
            muro = Square(0.8, stroke_width=0, fill_color=col, fill_opacity=1).move_to([2.6, y, 0])
            tenda = VGroup(*[Rectangle(width=0.2, height=0.22, stroke_width=0, fill_color=BIANCO if j % 2 else ROSSO, fill_opacity=1).move_to([2.2 + 0.2 * j, y + 0.45, 0]) for j in range(5)])
            testo = VGroup(T(nome, 23, weight="BOLD"), T(f"prezzo {IST.prezzo[k]}", 20, GIALLO), T(f"qualità {IST.livello[k]} su 10", 20, BLU))
            for t, dy in zip(testo, (0.42, 0.0, -0.4)):
                t.move_to([3.35, y + dy, 0], [-1, 0, 0])
            self.neg.append(VGroup(muro, tenda, testo))
        self.pezzi = {}
        if scorte:
            self.metti_scorte()

    def metti_scorte(self):
        for k, y in enumerate(Y):
            self.pezzi[k] = T("1 pezzo", 19, VERDE).move_to([6.7, y, 0], [1, 0, 0])
        self.play(*[FadeIn(p) for p in self.pezzi.values()])

    def filo(self, n, k, durata=0.6):
        """Collega un posto a un negozio, con il voto scritto sul filo."""
        a, b = [-3.95, Y[CLIENTI.index(n)], 0], [2.05, Y[k], 0]
        linea = Line(a, b, color=GIALLO, stroke_width=6).set_z_index(-2)
        p = linea.point_from_proportion(0.15)
        voto = T(it(u(n, k), 2), 22, GIALLO, weight="BOLD").move_to(p)
        fondo = Rectangle(width=voto.width + 0.2, height=0.4, stroke_width=0, fill_color="#10151F", fill_opacity=1).move_to(p)
        self.fili[n] = VGroup(linea, fondo, voto)
        self.play(Create(linea), run_time=durata)
        self.play(FadeIn(fondo), FadeIn(voto), run_time=0.2)

    def via_fili(self):
        self.play(*[FadeOut(f) for f in self.fili.values()], run_time=0.5)
        self.fili = {}


class Negozi1(Mercato):
    """Budget, prezzi, qualità e il voto."""

    def construct(self):
        self.titolo("Le guardie vanno a fare spese", "Punto 3: chi compra che cosa?")
        self.scena()
        self.narra("La città ha le sue tre guardie: Piazza, Porto e Forno. Ora serve l'attrezzatura.")
        self.play(*[FadeIn(p) for p in self.posti.values()])
        self.narra("Ogni posto ha un gruzzolo diverso, deciso dalla sorte. Il Porto è il più povero: 25 monete.")
        assert IST.budget == {"Piazza": 75, "Porto": 25, "Forno": 70}
        self.play(*[FadeIn(n) for n in self.neg])
        self.narra("In città ci sono tre negozi. Ognuno vende un solo prodotto, con un prezzo e una qualità.")
        assert IST.prezzo == (46, 60, 7) and IST.livello == (9, 4, 10)
        self.narra("L'Officina è un affare: costa 7 monete ed è la migliore. L'Emporio è caro e scadente.")
        vietati = [k for k in range(3) if u("Porto", k) is None]
        assert vietati == [0, 1]
        rossi = [Line([-3.95, Y[1], 0], [2.05, Y[k], 0], color=ROSSO, stroke_width=5).set_z_index(-2) for k in vietati]
        self.play(*[Create(r) for r in rossi])
        self.narra("Prima regola: se il prezzo supera il gruzzolo, non si compra. Il Porto può andare solo all'Officina.")
        self.play(*[FadeOut(r) for r in rossi])
        self.narra("Seconda cosa: quanto è contento chi compra? Gli diamo un voto da 0 a 1.")
        self.narra("Metà del voto è la qualità. L'altra metà è quanta parte del gruzzolo resta in tasca.")
        q, resta = IST.livello[0] / 10, 1 - IST.prezzo[0] / IST.budget["Piazza"]
        assert abs((q + resta) / 2 - u("Piazza", 0)) < 1e-9 and ma.LAM == 0.5
        self.narra("Esempio: la Piazza alla Bottega. La qualità è 9 su 10, cioè 0,9.")
        self.narra(f"Spende 46 monete su 75: gliene restano 29, cioè il {round(resta * 100)}%. In numeri, {it(resta, 2)}.")
        self.filo("Piazza", 0)
        self.narra(f"La media tra {it(q)} e {it(resta, 2)} fa {it(u('Piazza', 0), 2)}: è il voto della Piazza per la Bottega.", 0.5)
        self.narra("L'obiettivo del sindaco: rendere più grande possibile la somma dei voti di tutti.", 0.5)


class Negozi2(Mercato):
    """Caso 1 e caso 2."""

    def construct(self):
        self.scena()
        self.add(*self.posti.values(), *self.neg)
        self.narra("Primo caso: i magazzini sono pieni, ce n'è per tutti.")
        inf = ma.assegna_capacita_infinita(IST)
        assert set(inf.values()) == {2}
        for n in CLIENTI:
            self.filo(n, inf[n])
        w1 = ma.social_welfare(IST, inf)
        self.narra("Facile: ognuno va nel negozio che preferisce, e nessuno dà fastidio agli altri. Tutti all'Officina!")
        self.narra(f"La somma dei voti è {it(w1, 2)}. Meglio di così non si può: ognuno ha già il suo massimo.")
        self.via_fili()
        self.narra("Secondo caso: ogni negozio ha un pezzo solo. E all'Officina vogliono andarci in tre...")
        self.metti_scorte()

        greedy = ma.assegna_greedy(UNO, seed=SEED_GREEDY)
        ordine = list(CLIENTI)
        random.Random(SEED_GREEDY).shuffle(ordine)  # lo stesso ordine che usa assegna_greedy
        assert greedy == {"Piazza": 2, "Porto": None, "Forno": 0}
        self.narra("Prova numero uno: chi prima arriva, meglio alloggia.")
        dopo_piazza = ordine.index("Porto") > ordine.index("Piazza")
        assert dopo_piazza
        for n in ordine:
            k = greedy[n]
            if k is None:
                x = self.cerchio_su(n)
                self.narra("Per il Porto non c'è più niente: l'unico negozio alla sua portata è rimasto vuoto.")
                self.play(FadeOut(x), run_time=0.2)
            else:
                self.filo(n, k)
                self.vuota(k)
                self.narra("Arriva la Piazza e prende l'affare dell'Officina." if n == "Piazza" else "Il Forno trova l'Officina vuota e ripiega sulla Bottega.")
        wg = ma.social_welfare(UNO, greedy)
        self.narra(f"Somma dei voti: {it(wg, 2)}. E il Porto è rimasto a mani vuote.", 0.5)
        self.via_fili()
        self.play(*[FadeOut(p) for p in self.pezzi.values()], run_time=0.2)
        self.metti_scorte()

        ott = ma.assegna_capacita_limitata(UNO)
        assert ott == {"Piazza": 1, "Porto": 2, "Forno": 0}
        self.narra("Prova numero due: decide il sindaco, guardando tutti insieme.")
        testi = {"Porto": "L'Officina va al Porto: è l'unico che non ha alternative.",
                 "Forno": "Il Forno va alla Bottega...", "Piazza": "...e la Piazza, che è la più ricca, si accontenta dell'Emporio."}
        for n in ("Porto", "Forno", "Piazza"):
            self.filo(n, ott[n])
            self.vuota(ott[n])
            self.narra(testi[n])
        wo = ma.social_welfare(UNO, ott)
        assert wo > wg and None not in ott.values()
        self.narra(f"Somma dei voti: {it(wo, 2)}, contro {it(wg, 2)} di prima. E nessuno resta fuori.", 0.5)
        assert u("Piazza", 1) < u("Piazza", 2)
        self.narra(f"La Piazza ci rimette: il suo voto passa da {it(u('Piazza', 2), 2)} a {it(u('Piazza', 1), 2)}. Ma la città nel suo insieme sta meglio.", 0.5)
        self.narra("Con tre clienti si vede a occhio. Con cento ci pensa un algoritmo, che trova sempre la somma più alta.", 0.5)

    def cerchio_su(self, n):
        from manim import Circle
        c = Circle(0.8, color=ROSSO, stroke_width=6).move_to([-4.6, Y[CLIENTI.index(n)], 0])
        self.play(Create(c), run_time=0.3)
        return c

    def vuota(self, k):
        self.remove(self.pezzi[k])
        self.pezzi[k] = T("finito", 19, ROSSO).move_to([6.7, Y[k], 0], [1, 0, 0])
        self.add(self.pezzi[k])


class Negozi3(Mercato):
    """La città della traccia, le parole dell'esame e il riassunto di tutto."""

    def construct(self):
        righe = tabella("matching_traccia.csv")
        def fuori(caso):
            return [r for r in righe if r[f"vendor_caso_{caso}"] in ("", "-", "None", "nan")]
        assert (len(righe), len(fuori(1)), len(fuori(2))) == (13, 1, 4)
        assert int(fuori(1)[0]["budget"]) == 6
        n = T("13 guardie, 5 negozi", 44, GIALLO, weight="BOLD").move_to([0, 0.8, 0])
        self.play(FadeIn(n))
        self.narra("E nella città della traccia? Lì le guardie sono 13, e i negozi cinque.")
        self.play(FadeOut(n), run_time=0.4)
        g = self.barre("Guardie rimaste senza attrezzatura, su 13", [("Magazzini pieni", 1, VERDE), ("Due pezzi per negozio", 4, ROSSO)], 6, d=0)
        self.narra("Con i magazzini pieni resta fuori solo una guardia: ha 6 monete, non bastano per nessun negozio.")
        self.narra("Con due pezzi per negozio i pezzi sono 10. Le guardie che restano fuori diventano quattro.", 0.5)
        self.play(FadeOut(g))
        medie = next(r for r in tabella("matching_confronto.csv") if r["grafo"].startswith("Assignment"))
        ricchi, poveri = float(medie["budget_medio_abbinati"]), float(medie["budget_medio_esclusi_capacita"])
        self.narra("Chi resta fuori quando i pezzi non bastano? Ecco la media su 20 mercati diversi.")
        g = self.barre("Gruzzolo medio, in monete", [("Chi compra", ricchi, VERDE), ("Chi resta fuori", poveri, ROSSO)], 85)
        self.narra("In media, chi ha meno soldi. La somma più alta non è per forza la più giusta.", 0.5)
        self.play(FadeOut(g))
        perc = float(medie["greedy_su_ottimo_%"])
        g = self.barre("Somma dei voti, fatta 100 quella del sindaco", [("Decide il sindaco", 100, GIALLO), ("Chi prima arriva", perc, BLU)], 120)
        self.narra("E «chi prima arriva»? Si ferma a circa il 90% del risultato migliore. Decidere insieme conviene.", 0.5)
        self.play(FadeOut(g))
        self.pulisci()
        d = self.dizionario([
            ("il sindaco", "planner", "Il sindaco che decide per tutti è il planner."),
            ("un negozio", "vendor", "Il negozio è un vendor."),
            ("il gruzzolo", "budget", "Il gruzzolo è il budget. Se il prezzo lo supera, la coppia è incompatibile."),
            ("la qualità", "security level", "La qualità del prodotto è il security level."),
            ("il voto di chi compra", "utility", "Il voto che misura quanto è contento chi compra è la utility."),
            ("la somma dei voti", "social welfare", "La somma dei voti, quella da massimizzare, è il social welfare."),
            ("restare a mani vuote", "unmatched", "E chi resta senza niente è unmatched."),
        ])
        self.play(FadeOut(d), FadeOut(self.frase))
        t = VGroup(T("Tutto il progetto in tre frasi", 34, weight="BOLD").move_to([0, 3.0, 0]))
        self.play(FadeIn(t))
        for y, col, a, b in ((1.7, BLU, "Punto 1", "ognuno pensa a sé, e la città si organizza da sola"),
                             (0.6, GIALLO, "Punto 2", "la squadra misura il merito, e chiama chi conta di più"),
                             (-0.5, VERDE, "Punto 3", "le guardie comprano, cercando il meglio per tutti")):
            r = VGroup(T(a, 28, col, weight="BOLD").move_to([-5.8, y, 0], [-1, 0, 0]), T(b, 26).move_to([-3.9, y, 0], [-1, 0, 0]))
            assert r.get_right()[0] < 7
            self.play(FadeIn(r))
            self.wait(2.2)
        self.narra("Strade illuminate, nessuna guardia di troppo, spesa fatta. La città può dormire tranquilla.", 1.5)
        self.pulisci()
