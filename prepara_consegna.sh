#!/bin/sh
# Prepara la cartella da consegnare: consegna/Alfredo_Faro_AGT_Project/
#   sh prepara_consegna.sh
# Da rilanciare dopo ogni modifica a report, slide o codice: la cartella viene
# rifatta da capo, quindi non va modificata a mano. Lo zip si crea da lì.
set -e
cd "$(dirname "$0")"
DEST=consegna/Alfredo_Faro_AGT_Project
PDF=documentazione/pdf
rm -rf "$DEST"
mkdir -p "$DEST"

# codice, test, risultati e figure: solo i file nel repository (niente .venv e cache)
git ls-files progetto | grep -v '\.gitkeep$' | while read -r f; do
  g="$DEST/${f#progetto/}"
  mkdir -p "$(dirname "$g")"
  cp "$f" "$g"
done

# Report in entrambe le lingue; presentazione principale in inglese (scelta 1/1).
# Le slide originali restano nel repository per confronto, l'italiano per studio.
cp "$PDF/[CONSEGNA] Report_AGT.pdf"    "$DEST/Report.pdf"
cp "$PDF/[CONSEGNA] Report_AGT_IT.pdf" "$DEST/Report_IT.pdf"
cp "$PDF/[CONSEGNA] Slide_AGT_Discussione.pdf" "$DEST/Slides.pdf"
echo "Pronta: $DEST ($(find "$DEST" -type f | wc -l) file, $(du -sh "$DEST" | cut -f1))"
