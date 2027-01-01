"""Prepara una consegna compatta senza modificare il progetto di sviluppo.

App, test e __init__.py restano nel repository e non vengono copiati. La lista
esplicita degli input evita cache, ambienti virtuali e altri file accidentali.
"""
from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOME = "Alfredo_Faro_AGT_Project"


def prepara() -> None:
    base = ROOT / "consegna"
    base.mkdir(exist_ok=True)
    base = base.resolve()
    if base != ROOT / "consegna":
        raise ValueError("La cartella consegna deve trovarsi nel repository.")
    destinazione = base / NOME
    archivio = base / f"{NOME}.zip"
    if destinazione.is_symlink() or archivio.is_symlink():
        raise ValueError("La destinazione non puo essere un collegamento simbolico.")
    if destinazione.resolve().parent != base or archivio.resolve().parent != base:
        raise ValueError("Destinazione fuori dalla cartella consegna.")

    inputs = {
        ROOT / "progetto" / "esperimenti.py": "esperimenti.py",
        ROOT / "documentazione" / "README_consegna.md": "README.md",
        ROOT / "documentazione" / "pdf" / "[CONSEGNA] Report_AGT.pdf": "Report.pdf",
        ROOT / "documentazione" / "pdf" / "[CONSEGNA] Report_AGT_IT.pdf": "Report_IT.pdf",
        ROOT / "documentazione" / "pdf" / "[CONSEGNA] Slide_AGT_Discussione.pdf": "Slides.pdf",
    }
    for nome in ["grafi.py", "strategico.py", "coalizionale.py", "matching.py"]:
        inputs[ROOT / "progetto" / "src" / nome] = f"src/{nome}"
    for cartella, estensioni in [("results", {".csv", ".md"}), ("figure", {".png"})]:
        for fonte in sorted((ROOT / "progetto" / cartella).iterdir()):
            if fonte.is_file() and fonte.suffix in estensioni:
                inputs[fonte] = f"{cartella}/{fonte.name}"
    for fonte in inputs:
        if not fonte.is_file():
            raise FileNotFoundError(f"File da compilare o generare prima della consegna: {fonte}")

    # Mantiene le versioni del progetto per le sole dipendenze operative.
    richiesti = {"networkx", "numpy", "scipy", "pandas", "matplotlib"}
    righe = []
    trovati = set()
    for riga in (ROOT / "progetto" / "requirements.txt").read_text(encoding="utf-8").splitlines():
        pacchetto = riga.split("==", 1)[0].strip()
        if pacchetto in richiesti:
            righe.append(riga.split("#", 1)[0].strip())
            trovati.add(pacchetto)
    if trovati != richiesti:
        raise ValueError("Dipendenze operative incomplete nel requirements del progetto.")

    # Costruisce prima una copia completa; sostituisce solo il percorso verificato.
    with tempfile.TemporaryDirectory(prefix=".preparazione-", dir=base) as temporaneo:
        staging = Path(temporaneo) / NOME
        staging.mkdir()
        for fonte, relativo in inputs.items():
            target = staging / relativo
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(fonte, target)
        (staging / "requirements.txt").write_text(
            "# Runtime dependencies; Python 3.13 or 3.14.\n" + "\n".join(righe) + "\n",
            encoding="utf-8",
        )
        proibiti = {"app.py", "__init__.py", "pytest.ini"}
        for file in staging.rglob("*"):
            if file.name in proibiti or any(p in {"app", "tests", "__pycache__", ".venv"} for p in file.parts):
                raise ValueError(f"File escluso presente nella consegna: {file}")
        if destinazione.exists():
            if destinazione.resolve() != base / NOME or not destinazione.is_dir():
                raise ValueError("Percorso esistente non valido per la sostituzione.")
            print(f"Sostituzione della sola destinazione verificata: {destinazione}")
            shutil.rmtree(destinazione)
        staging.rename(destinazione)

    # Lo zip contiene una sola cartella principale e le stesse esclusioni.
    with tempfile.NamedTemporaryFile(prefix=".archivio-", suffix=".zip", dir=base, delete=False) as f:
        zip_temporaneo = Path(f.name)
    try:
        with zipfile.ZipFile(zip_temporaneo, "w", zipfile.ZIP_DEFLATED) as z:
            for file in sorted(destinazione.rglob("*")):
                if file.is_file():
                    z.write(file, file.relative_to(base).as_posix())
        zip_temporaneo.replace(archivio)
    finally:
        if zip_temporaneo.exists():
            zip_temporaneo.unlink()
    print(f"Pronta: {destinazione}")
    print(f"ZIP: {archivio}")
    print(f"File: {sum(p.is_file() for p in destinazione.rglob('*'))}")


if __name__ == "__main__":
    prepara()
