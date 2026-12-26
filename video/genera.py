"""Genera il video: rendering delle scene in parallelo, poi unione in un solo MP4.

    D:/Manim/venv/Scripts/python video/genera.py        (1080p, 30 fps)
    D:/Manim/venv/Scripts/python video/genera.py -b     (bozza veloce, 480p)
    D:/Manim/venv/Scripts/python video/genera.py ParteC (rifà solo quella scena e riunisce)

Tutto l'output va in D:/Manim (su C: c'è poco spazio); nel repository restano solo i sorgenti.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import av

QUI, FUORI = Path(__file__).resolve().parent, Path("D:/Manim")
SCENE = ["ParteA", "ParteB", "ParteC"]
bozza = "-b" in sys.argv
scelte = [s for s in SCENE if s in sys.argv] or SCENE
qualita = ["-r", "854,480", "--fps", "10"] if bozza else ["-r", "1920,1080", "--fps", "30"]
nome = "S3_BRD_bozza" if bozza else "S3_BRD"
ambiente = {**os.environ, "TMP": str(FUORI / "tmp"), "TEMP": str(FUORI / "tmp"), "PYTHONIOENCODING": "utf-8"}

inizio = time.time()
processi = []
for s in SCENE:
    media = FUORI / "media" / nome / s  # una cartella per scena: i processi non si pestano i piedi
    if s not in scelte:  # si riusa il rendering precedente
        processi.append((s, media, None))
        continue
    log = open(FUORI / "tmp" / f"{s}.log", "w", encoding="utf-8")
    processi.append((s, media, subprocess.Popen(
        [sys.executable, "-m", "manim", "render", *qualita, "--progress_bar", "none",
         "--media_dir", str(media), "-o", s, str(QUI / "s3_brd.py"), s],
        env=ambiente, cwd=FUORI, stdout=log, stderr=subprocess.STDOUT)))
falliti = [s for s, _, p in processi if p and p.wait() != 0]
if falliti:
    sys.exit(f"Scene fallite: {falliti} (log in {FUORI / 'tmp'})")

# unione senza ricodifica: le scene hanno tutte lo stesso formato
(FUORI / "video").mkdir(exist_ok=True)
uscita = FUORI / "video" / f"{nome}.mp4"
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
