"""Video di ripasso, consegna S3: trovare un Pure Nash Equilibrium con la BRD.

Extra personale: non fa parte della consegna. Si genera con video/genera.py.
A sinistra la frase della traccia, a destra l'oggetto che si costruisce.
Nessun numero è scritto a mano: mosse, payoff, potenziale e archi scoperti
vengono dalle funzioni di progetto/src.
Tre scene indipendenti (si possono renderizzare in parallelo):
ParteA = dinamica, ParteB = prova dell'equilibrio, ParteC = prova di minimalità.
"""
import sys
from pathlib import Path

from manim import (LEFT, RIGHT, Circle, DashedLine, FadeIn, FadeOut, Line, Rectangle,
                   Scene, Text, VGroup, VMobject, config)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "progetto"))
from src import strategico as st  # noqa: E402
from src.grafi import (POS_TRACCIA, S_TRACCIA, archi_scoperti, grafo_traccia,  # noqa: E402
                       is_minimal, is_security_set)

SFONDO, PANNELLO = "#10151F", "#1A2230"
ROSSO, BIANCO, GRIGIO = "#E5484D", "#F4F6FA", "#93A0B5"
VERDE, GIALLO, BLU = "#3FB68B", "#F5B83D", "#6CA8FF"
FONT = "Segoe UI"
config.background_color = SFONDO

G = grafo_traccia()
SEED = 0  # lo stesso di esperimenti.py e di figure/brd_traccia.png


def registra_brd():
    """Esegue la vera BRD annotando ogni turno: (nodo, azione prima, best response, profilo)."""
    turni, originale = [], st.best_response

    def spia(G, s, i, c=st.C, alfa=st.ALFA):
        br = originale(G, s, i, c, alfa)
        turni.append((i, s[i], br, dict(s)))
        return br

    st.best_response = spia
    try:
        r = st.best_response_dynamics(G, seed=SEED)
    finally:
        st.best_response = originale
    assert r.convergenza and len(turni) % len(G) == 0
    return r, turni


RIS, TURNI = registra_brd()
FINALE, S_FIN = RIS.profilo, RIS.insieme


def num(x):
    """Numero con il segno meno tipografico e senza -0."""
    return f"{x + 0.0:.1f}".replace("-", "−")


def T(t, size=22, color=BIANCO, **k):
    return Text(t, font=FONT, font_size=size, color=color, **k)


class Base(Scene):
    def cornice(self, attiva, funzione):
        """Pannello della traccia, grafo, barra delle consegne."""
        self.voci = {}
        self.add(Rectangle(width=4.5, height=6.35, stroke_width=0, fill_color=PANNELLO,
                           fill_opacity=1).move_to([-4.75, 0.7, 0]))
        self.add(T("LA TRACCIA", 18, BLU, weight="BOLD").move_to([-6.8, 3.55, 0], LEFT))
        frasi = {
            "trovare": "“… trovate un\nPure Nash Equilibrium.”",
            "nash": "“… i Pure Nash Equilibria del\ngioco corrispondono ai minimal\nnetwork security sets.”",
            "minimale": "“S è un network security set\ne S \\ {i} non è un network\nsecurity set, per ogni nodo i ∈ S.”",
        }
        frase = T(frasi[attiva], 20, GIALLO, line_spacing=0.8).move_to([-6.8, 2.6, 0], LEFT)
        assert frase.width < 4.2
        self.add(frase)
        self.add(Line([-6.8, 1.8, 0], [-2.7, 1.8, 0], color=GRIGIO, stroke_width=1))
        # barra in basso: consegne del punto 1 e funzione del codice
        x = -6.8
        for nome, col in (("S1 gioco ✓", VERDE), ("S2 payoff ✓", VERDE),
                          ("S3 equilibrio", GIALLO), ("S4 confronto", GRIGIO)):
            t = T(nome, 17, col).move_to([x, -3.75, 0], LEFT)
            self.add(t)
            self.barra = getattr(self, "barra", {}) | {nome[:2]: t}
            x += t.width + 0.45
        self.add(Text(funzione, font="Consolas", font_size=17, color=BLU).move_to([6.8, -3.75, 0], RIGHT))
        # grafo, con le posizioni della figura della traccia
        cx, cy = 2.37, -2.605
        self.p = {n: [(a - cx) * 1.5 + 0.95, (b - cy) * 1.5 + 0.65, 0] for n, (a, b) in POS_TRACCIA.items()}
        self.archi, self.nodi = {}, {}  # arco -> (stile, oggetto)
        for n in G:
            c = Circle(0.23, stroke_color=GRIGIO, stroke_width=2, fill_opacity=1).move_to(self.p[n])
            self.nodi[n] = c
            self.add(c)
        self.etichette, self.dentro = {}, {}
        for n in G:
            self.etichette[n] = T(str(n), 17, weight="BOLD").move_to(self.p[n])
            self.add(self.etichette[n])
        for y, col, t in ((-2.15, VERDE, "arco sicuro"), (-1.8, GIALLO, "arco scoperto")):
            seg = Line if col == VERDE else DashedLine
            self.add(seg([-6.75, y, 0], [-6.25, y, 0], color=col, stroke_width=4), T(t, 16, GRIGIO).move_to([-6.1, y, 0], LEFT))
        for x, col, t in ((-4.3, ROSSO, "nel set"),):
            self.add(Circle(0.1, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x, -1.8, 0]),
                     T(t, 16, GRIGIO).move_to([x + 0.2, -1.8, 0], LEFT),
                     Circle(0.1, stroke_width=0, fill_color=BIANCO, fill_opacity=1).move_to([x, -2.15, 0]),
                     T("fuori", 16, GRIGIO).move_to([x + 0.2, -2.15, 0], LEFT))

    def stato(self, S, evidenzia=(), durata=0.4):
        """Porta il disegno all'insieme S animando solo ciò che cambia (durata=0: subito)."""
        S, ev = set(S), {frozenset(e) for e in evidenzia}
        scoperti = {frozenset(e) for e in archi_scoperti(G, S)}
        anim = []
        for u, v in G.edges:
            e = frozenset((u, v))
            stile = ("scoperto", e in ev) if e in scoperti else ("sicuro", False)
            vecchio = self.archi.get(e)
            if vecchio and vecchio[0] == stile:
                continue
            if stile[0] == "scoperto":
                nuovo = DashedLine(self.p[u], self.p[v], color=GIALLO, stroke_width=9 if stile[1] else 4)
            else:
                nuovo = Line(self.p[u], self.p[v], color=VERDE, stroke_width=3)
            nuovo.set_z_index(-1)
            if vecchio:
                anim.append(FadeOut(vecchio[1]))
            anim.append(FadeIn(nuovo))
            self.archi[e] = (stile, nuovo)
        for n in G:
            dentro = n in S
            if self.dentro.get(n) != dentro:
                self.dentro[n] = dentro
                anim.append(self.nodi[n].animate.set_fill(ROSSO if dentro else BIANCO, opacity=1))
                anim.append(self.etichette[n].animate.set_color(BIANCO if dentro else SFONDO))
        if durata and anim:
            self.play(*anim, run_time=durata)
        else:  # stato iniziale della scena
            self.add(*[o for _, o in self.archi.values()])
            for n in G:
                self.nodi[n].set_fill(ROSSO if n in S else BIANCO, opacity=1)
                self.etichette[n].set_color(BIANCO if n in S else SFONDO)

    def scrivi(self, chiave, testo, x, y, size=22, color=BIANCO, lato=LEFT, **k):
        """Sostituisce il testo di una voce (testo vuoto = la toglie)."""
        if chiave in self.voci:
            self.remove(self.voci.pop(chiave))
        if testo:
            t = T(testo, size, color, **k).move_to([x, y, 0], lato)
            self.voci[chiave] = t
            self.add(t)

    def sottotitolo(self, testo, attesa=0.0):
        if "sub" in self.voci:
            self.remove(self.voci.pop("sub"))
        t = T(testo, 25).move_to([0, -3.1, 0])
        assert t.width < 13.8, testo
        self.voci["sub"] = t
        self.play(FadeIn(t), run_time=0.3)
        if attesa:
            self.wait(attesa)

    def dato(self, riga, nome, valore, color=BIANCO):
        """Riga della colonna di destra: nome piccolo e valore grande."""
        y = 3.5 - riga * 0.95
        self.scrivi(f"n{riga}", nome, 4.75, y, 16, GRIGIO)
        self.scrivi(f"v{riga}", valore, 4.75, y - 0.38, 30, color, weight="BOLD")

    def anello(self, n, color=BLU):
        a = Circle(0.33, color=color, stroke_width=6).move_to(self.p[n])
        self.add(a)
        return a


class ParteA(Base):
    """La Best Response Dynamics, turno per turno."""

    def tavola(self, i, s, br):
        """Il calcolo del nodo di turno, con i payoff del codice."""
        fuori = sum(s[j] == 0 for j in G.neighbors(i))
        e, r = st.payoff_azione(G, s, i, 1), st.payoff_azione(G, s, i, 0)
        self.scrivi("t0", f"Tocca al nodo {i}", -6.8, 1.45, 25, BLU, weight="BOLD")
        self.scrivi("t1", f"vicini fuori dal set: {fuori}", -6.8, 0.95, 20, GRIGIO)
        self.scrivi("t2", f"stare dentro: {num(e)}", -6.8, 0.4, 24, VERDE if br else BIANCO)
        self.scrivi("t3", f"stare fuori: {num(r)}", -6.8, -0.05, 24, BIANCO if br else VERDE)
        verbo = ("entra" if br else "esce") if br != s[i] else ("resta dentro" if br else "resta fuori")
        self.scrivi("t4", f"→ {verbo}", -6.8, -0.65, 28, GIALLO if br != s[i] else GRIGIO, weight="BOLD")

    def grafico(self, valori):
        """Il potenziale dopo ogni mossa."""
        if hasattr(self, "curva"):
            self.remove(self.curva)
        n = max(RIS.extra["mosse"], 1)
        basso, alto = -30.0, 0.0
        punti = [[4.8 + 2.0 * k / n, -2.35 + 1.6 * (v - basso) / (alto - basso), 0] for k, v in enumerate(valori)]
        self.curva = VGroup(Circle(0.06, color=GIALLO, fill_opacity=1).move_to(punti[-1]))
        if len(punti) > 1:
            self.curva.add(VMobject(color=GIALLO, stroke_width=4).set_points_as_corners(punti))
        self.add(self.curva)

    def contatori(self, giro, s):
        S = st.insieme_da_profilo(s)
        self.dato(0, "giro", giro)
        self.dato(1, "nodi nel set", str(len(S)), ROSSO)
        k = len(archi_scoperti(G, S))
        self.dato(2, "archi scoperti", str(k), GIALLO if k else VERDE)
        self.dato(3, "potenziale Φ", num(st.potenziale(G, s)))

    def construct(self):
        self.cornice("trovare", "best_response_dynamics()")
        s = {i: 0 for i in G}
        phi = [st.potenziale(G, s)]
        self.stato((), durata=0)
        self.contatori("0", s)
        self.add(T("Φ a ogni mossa", 16, GRIGIO).move_to([4.75, -0.45, 0], LEFT))
        self.add(Line([4.75, -2.4, 0], [6.9, -2.4, 0], color=GRIGIO, stroke_width=1.5))
        self.grafico(phi)
        self.sottotitolo("Si parte da zero: nessun nodo è nel set, tutti i 30 archi sono scoperti.", 3.5)
        self.scrivi("t0", "La regola (S2)", -6.8, 1.45, 25, BLU, weight="BOLD")
        self.scrivi("t2", f"entrare costa {st.C}", -6.8, 0.75, 22)
        self.scrivi("t3", f"restare fuori costa {st.ALFA:.0f} per\nogni vicino fuori anche lui", -6.8, 0.05, 22, line_spacing=0.8)
        self.sottotitolo("Ogni nodo pensa solo al proprio costo. Nessuno coordina il gruppo.", 4.5)
        self.sottotitolo("Best Response Dynamics: uno alla volta, ognuno sceglie ciò che gli conviene.", 3.5)

        n, spiegato_fuori = len(G), False
        for k, (i, prima, br, prof) in enumerate(TURNI):
            giro, pos = k // n + 1, k % n
            if pos == 0:
                for q in ("t0", "t1", "t2", "t3", "t4"):
                    self.scrivi(q, "", 0, 0)
                self.contatori(str(giro), prof)
                testo = {1: "Giro 1: tutti partono da fuori, in ordine casuale.",
                         2: "Giro 2: stessi nodi, nuovo ordine. Qualcuno ora è di troppo?",
                         3: "Giro 3: c'è ancora qualcuno che vuole cambiare?"}[giro]
                self.sottotitolo(testo, 1.8)
            self.tavola(i, prof, br)
            a = self.anello(i, GIALLO if br != prima else BLU)
            cambia = br != prima
            if cambia:
                nuovo = {**prof, i: br}
                e, r = st.payoff_azione(G, prof, i, 1), st.payoff_azione(G, prof, i, 0)
                if giro == 1 and pos == 0:
                    self.sottotitolo(f"Nodo {i}: fuori pagherebbe {num(-r)}, dentro solo {num(-e)}. Entra.", 3.5)
                elif giro == 2:
                    self.sottotitolo(f"Nodo {i}: tutti i suoi vicini sono già nel set. Uscendo passa da {num(e)} a {num(r)}.", 3.5)
                else:
                    self.wait(0.5 if pos > 3 else 1.0)
                delta = st.potenziale(G, nuovo) - st.potenziale(G, prof)
                guadagno = st.payoff_azione(G, prof, i, br) - st.payoff_azione(G, prof, i, prima)
                assert abs(delta - guadagno) < 1e-9 and delta > 0  # exact potential game
                self.stato(st.insieme_da_profilo(nuovo))
                phi.append(st.potenziale(G, nuovo))
                self.contatori(str(giro), nuovo)
                self.grafico(phi)
                if giro == 1 and pos == 0:
                    self.wait(1.2)
                    self.sottotitolo(f"I suoi 3 archi ora sono sicuri. Lui guadagna {num(guadagno)}, e il potenziale Φ sale di {num(delta)}.", 4)
                    self.sottotitolo("Avanti con gli altri: a ogni mossa Φ sale, quindi non si può girare in tondo.")
                else:
                    self.wait(2.0 if giro == 2 else (0.6 if pos > 3 else 1.0))
                    if giro == 2:
                        self.sottotitolo("Gli archi restano tutti sicuri, con un nodo in meno. Avanti.")
            elif giro == 1 and not spiegato_fuori:
                spiegato_fuori = True
                self.sottotitolo(f"Nodo {i}: i suoi vicini sono già tutti nel set. Restare fuori gli costa 0.", 3.5)
                self.sottotitolo("Chi ha ancora un vicino fuori entra, gli altri restano dove sono.")
            else:
                self.wait(0.7 if giro == 1 else 0.3)
            self.remove(a)
            if giro == 1 and pos == n - 1:
                S = st.insieme_da_profilo({**prof, i: br})
                assert is_security_set(G, S) and not is_minimal(G, S)
                self.sottotitolo(f"Fine giro 1: {len(S)} nodi e nessun arco scoperto. È un security set, ma non minimale.", 4)
        for q in ("t0", "t1", "t2", "t3", "t4"):
            self.scrivi(q, "", 0, 0)
        self.sottotitolo("Un giro intero senza cambiamenti: l'algoritmo si ferma.", 3)
        self.sottotitolo(f"Risultato: {len(S_FIN)} nodi. Ma è davvero un equilibrio? Verifichiamolo.", 3)


class ParteB(Base):
    """Prova dell'equilibrio: nessuno guadagna cambiando scelta da solo."""

    def construct(self):
        self.cornice("nash", "is_pure_nash()")
        self.stato(S_FIN, durata=0)
        self.dato(0, "nodi controllati", f"0 / {len(G)}")
        self.dato(1, "vogliono cambiare", "0", VERDE)
        self.sottotitolo("Prova 1: chiediamo a ogni nodo «se cambi scelta da solo, ci guadagni?»", 3.5)
        for k, i in enumerate(sorted(G), 1):
            ora = st.payoff_azione(G, FINALE, i, FINALE[i])
            altro = st.payoff_azione(G, FINALE, i, 1 - FINALE[i])
            assert altro < ora
            a = self.anello(i)
            self.scrivi("t0", f"Nodo {i}: {'nel set' if FINALE[i] else 'fuori'}", -6.8, 1.45, 25, BLU, weight="BOLD")
            self.scrivi("t2", f"payoff adesso: {num(ora)}", -6.8, 0.75, 23, VERDE)
            self.scrivi("t3", f"se {'uscisse' if FINALE[i] else 'entrasse'}: {num(altro)}", -6.8, 0.25, 23)
            self.wait(1.6 if k <= 3 else 0.6)
            self.scrivi("t4", "→ non gli conviene ✓", -6.8, -0.4, 25, VERDE, weight="BOLD")
            self.dato(0, "nodi controllati", f"{k} / {len(G)}")
            self.wait(1.4 if k <= 3 else 0.55)
            self.scrivi("t4", "", 0, 0)
            self.remove(a)
            self.nodi[i].set_stroke(VERDE, width=6)
        assert st.is_pure_nash(G, FINALE)
        self.scrivi("t4", "✓ Pure Nash Equilibrium", -6.8, -0.4, 25, VERDE, weight="BOLD")
        self.sottotitolo("Nessuno dei 20 vuole cambiare: è un Pure Nash Equilibrium.", 4)


class ParteC(Base):
    """Prova di minimalità: senza un qualsiasi nodo resta un arco scoperto."""

    def construct(self):
        self.cornice("minimale", "is_minimal()")
        self.stato(S_FIN, durata=0)
        self.dato(0, "nodi provati", f"0 / {len(S_FIN)}")
        self.dato(1, "si possono togliere", "0", VERDE)
        assert is_security_set(G, S_FIN)
        self.sottotitolo("Prova 2: ogni arco è verde, quindi è un security set. Ma serve proprio ogni nodo?", 4)
        self.sottotitolo("Togliamone uno alla volta e guardiamo cosa resta scoperto.", 1)
        for k, i in enumerate(sorted(S_FIN), 1):
            resto = S_FIN - {i}
            buchi = archi_scoperti(G, resto)
            assert buchi
            a = self.anello(i, GIALLO)
            self.scrivi("t0", f"Senza il nodo {i}", -6.8, 1.45, 25, BLU, weight="BOLD")
            self.scrivi("t2", "arco scoperto:" if len(buchi) == 1 else "archi scoperti:", -6.8, 0.85, 22)
            self.scrivi("t3", ", ".join(f"{u}–{v}" for u, v in buchi), -6.8, 0.35, 25, GIALLO, weight="BOLD")
            self.scrivi("t4", "→ il nodo serve ✓", -6.8, -0.3, 25, VERDE, weight="BOLD")
            self.dato(0, "nodi provati", f"{k} / {len(S_FIN)}")
            self.stato(resto, buchi)
            self.wait(2.4 if k <= 3 else 1.2)
            self.remove(a)
            for q in ("t2", "t3", "t4"):
                self.scrivi(q, "", 0, 0)
            self.scrivi("t0", f"Rimetto il nodo {i}", -6.8, 1.45, 25, GRIGIO, weight="BOLD")
            self.stato(S_FIN, durata=0.3)
        assert is_minimal(G, S_FIN)
        for q in ("t0", "t2", "t3"):
            self.scrivi(q, "", 0, 0)
        self.scrivi("t4", "✓ set minimale", -6.8, -0.3, 27, VERDE, weight="BOLD")
        fatto = T("S3 equilibrio ✓", 17, VERDE).move_to(self.barra["S3"].get_left(), LEFT)
        self.barra["S4"].shift([0.25, 0, 0])
        self.remove(self.barra["S3"])
        self.add(fatto)
        self.sottotitolo("Nessun nodo è di troppo: è un minimal network security set.", 4)
        assert is_minimal(G, S_TRACCIA) and len(S_TRACCIA) < len(S_FIN)
        self.stato(S_TRACCIA)
        self.dato(0, "set della figura", f"{len(S_TRACCIA)} nodi", ROSSO)
        self.dato(1, "set trovato da noi", f"{len(S_FIN)} nodi", ROSSO)
        self.scrivi("t4", "la figura della traccia", -6.8, -0.3, 23, BLU, weight="BOLD")
        self.sottotitolo(f"Questo è il set disegnato nella traccia: ha {len(S_TRACCIA)} nodi, il nostro {len(S_FIN)}. Sono minimali entrambi.", 5)
        self.stato(S_FIN)
        self.scrivi("t4", "", 0, 0)
        self.sottotitolo("«Minimale» vuol dire che nessun nodo è superfluo, non che il set sia il più piccolo.", 5)
        self.sottotitolo("Qui l'abbiamo visto su un grafo. Che valga sempre lo dice la dimostrazione nel report.", 5)
