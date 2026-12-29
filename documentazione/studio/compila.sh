#!/bin/sh
# Slide di studio sul codice (non sono da consegnare): controlli e figure, poi il PDF.
#   sh compila.sh             -> tutte, ../pdf/slide-<nome>.pdf
#   sh compila.sh strategico  -> solo quelle
export PATH="$LOCALAPPDATA/Programs/MiKTeX/miktex/bin/x64:$PATH"
cd "$(dirname "$0")" || exit 1
mkdir -p build figure ../pdf
[ $# -eq 0 ] && set -- grafi strategico algoritmi coalizionale

compila() {
  PYTHONUTF8=1 ../../progetto/.venv/Scripts/python "figure_$1.py" || return 1
  for i in 1 2; do
    if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build "Slide_$1.tex" > "build/Slide_$1.console" 2>&1; then
      echo "ERRORE in $1"; grep -A4 "^!" "build/Slide_$1.log" | head -20; return 1
    fi
  done
  cp "build/Slide_$1.pdf" "../pdf/slide-$1.pdf" && echo "OK -> pdf/slide-$1.pdf ($(grep -c Overfull "build/Slide_$1.log") overfull)"
}

esito=0; processi=""
for nome in "$@"; do compila "$nome" & processi="$processi $!"; done
for p in $processi; do wait "$p" || esito=1; done
exit $esito
