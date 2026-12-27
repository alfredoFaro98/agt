"""Genera il video: rendering delle scene in parallelo, poi unione in un solo MP4.

    D:/Manim/venv/Scripts/python video/genera.py S0_Storia           (1080p, 30 fps)
    D:/Manim/venv/Scripts/python video/genera.py S0_Storia -b        (bozza veloce, 480p)
    D:/Manim/venv/Scripts/python video/genera.py S0_Storia Storia2   (rifà solo quella scena e riunisce)

Tutto l'output va in D:/Manim (su C: c'è poco spazio); nel repository restano solo i sorgenti.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import av

QUI, FUORI = Path(__file__).resolve().parent, Path("D:/Manim")
EPISODI = {  # nome del video -> scene nell'ordine, come (sorgente, scena); l'ordine è quello di visione
    nome: [("cornici.py", f"Intro{n}"), *[(sorgente, s) for s in scene], ("cornici.py", f"Fine{n}")]
    for n, (nome, sorgente, scene) in enumerate([
        ("S0_Storia", "s0_storia.py", ["Storia1", "Storia2", "Storia3"]),
        ("S3_BRD", "s3_brd.py", ["ParteA", "ParteB", "ParteC"]),
        ("S4_TreModi", "s4_tremodi.py", ["Modi1", "Modi2", "Modi3"]),
        ("C_Merito", "c_merito.py", ["Merito1", "Merito2", "Merito3"]),
        ("M_Negozi", "m_negozi.py", ["Negozi1", "Negozi2", "Negozi3"]),
    ], 1)}
INSIEME = 3  # rendering contemporanei: il PC ha 4 core
if len(sys.argv) < 2 or sys.argv[1] not in EPISODI:
    sys.exit(f"Uso: genera.py EPISODIO [-b] [scene...], con EPISODIO in {list(EPISODI)}")
episodio = sys.argv[1]
SORGENTE = {s: f for f, s in EPISODI[episodio]}
SCENE = list(SORGENTE)
bozza = "-b" in sys.argv
scelte = [s for s in SCENE if s in sys.argv] or SCENE
qualita = ["-r", "854,480", "--fps", "10"] if bozza else ["-r", "1920,1080", "--fps", "30"]
nome = episodio + ("_bozza" if bozza else "")
numero = 1 + list(EPISODI).index(episodio)  # ordine di visione, davanti al nome del file
ambiente = {**os.environ, "TMP": str(FUORI / "tmp"), "TEMP": str(FUORI / "tmp"), "PYTHONIOENCODING": "utf-8",
            "PYTHONPATH": str(QUI)}

inizio = time.time()
processi = []
for s in SCENE:
    media = FUORI / "media" / nome / s  # una cartella per scena: i processi non si pestano i piedi
    if s not in scelte:  # si riusa il rendering precedente
        processi.append((s, media, None))
        continue
    while sum(p is not None and p.poll() is None for _, _, p in processi) >= INSIEME:
        time.sleep(0.5)
    log = open(FUORI / "tmp" / f"{s}.log", "w", encoding="utf-8")
    processi.append((s, media, subprocess.Popen(
        [sys.executable, "-m", "manim", "render", *qualita, "--progress_bar", "none",
         "--media_dir", str(media), "-o", s, str(QUI / SORGENTE[s]), s],
        env=ambiente, cwd=FUORI, stdout=log, stderr=subprocess.STDOUT)))
falliti = []
for s, _, p in processi:
    esito = p.wait() if p else 0
    if esito not in (0, 1):  # 1 = errore Python (assert); gli altri sono crash casuali di Manim: si riprova una volta
        print(f"{s}: crash ({esito}), riprovo")
        with open(FUORI / "tmp" / f"{s}.log", "a", encoding="utf-8") as log:
            esito = subprocess.run(p.args, env=ambiente, cwd=FUORI, stdout=log, stderr=subprocess.STDOUT).returncode
    if esito:
        falliti.append(s)
if falliti:
    sys.exit(f"Scene fallite: {falliti} (log in {FUORI / 'tmp'})")

# unione senza ricodifica: le scene hanno tutte lo stesso formato
(FUORI / "video").mkdir(exist_ok=True)
uscita = FUORI / "video" / f"{numero}_{nome}.mp4"
with av.open(str(uscita), "w") as out:
    flusso, scarto = None, 0
    for s, media, _ in processi:
        file = max(media.glob(f"videos/**/{s}.mp4"), key=lambda f: f.stat().st_mtime)
        with av.open(str(file)) as inp:
            v = inp.streams.video[0]
            if flusso is None:
                flusso = out.add_stream_from_template(v)
                base = v.time_base
            fine = 0
            for pacchetto in inp.demux(v):
                if pacchetto.dts is None:
                    continue
                pacchetto.time_base = v.time_base
                assert v.time_base == base
                fine = max(fine, pacchetto.pts + pacchetto.duration)
                pacchetto.pts += scarto
                pacchetto.dts += scarto
                pacchetto.stream = flusso
                out.mux(pacchetto)
            scarto += fine
print(f"{uscita}: {float(scarto * base):.0f} s di video, generato in {time.time() - inizio:.0f} s")
