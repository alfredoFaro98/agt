#!/bin/sh
# Slide di studio su grafi.py (non sono da consegnare): controlli e figure, poi il PDF.
#   sh compila.sh   -> ../pdf/slide-grafi.pdf
export PATH="$LOCALAPPDATA/Programs/MiKTeX/miktex/bin/x64:$PATH"
cd "$(dirname "$0")" || exit 1
mkdir -p build figure ../pdf
PYTHONUTF8=1 ../../progetto/.venv/Scripts/python figure_grafi.py || exit 1
for i in 1 2; do
  if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build Slide_grafi.tex > build/Slide_grafi.console 2>&1; then
    echo "ERRORE"; grep -A4 "^!" build/Slide_grafi.log | head -20; exit 1
  fi
done
cp build/Slide_grafi.pdf ../pdf/slide-grafi.pdf && echo "OK -> pdf/slide-grafi.pdf ($(grep -c Overfull build/Slide_grafi.log) overfull)"
