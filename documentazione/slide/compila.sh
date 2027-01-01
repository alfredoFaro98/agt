#!/bin/sh
# Compila le slide del progetto AGT, versione inglese e italiana insieme
# (vanno sempre aggiornate insieme, come per CCN+ nei progetti NAI).
#   sh compila.sh                 -> Slide_AGT e Slide_AGT_IT
#   sh compila.sh Slide_AGT       -> solo una
# Versione precedente per confronto -> ../pdf/ con [ARCHIVIO]; intermedi -> build/
# La versione di consegna si compila con compila_discussione.ps1.
export PATH="$LOCALAPPDATA/Programs/MiKTeX/miktex/bin/x64:$PATH"
cd "$(dirname "$0")"
mkdir -p build ../pdf
status=0
files="$@"; [ -z "$files" ] && files="Slide_AGT Slide_AGT_IT"
for f in $files; do
  f=${f%.tex}
  compiled=1
  for i in 1 2; do   # due passate: la seconda sistema la barra di navigazione di Madrid
    if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build "$f.tex" > "build/$f.console" 2>&1; then
      compiled=0
      break
    fi
  done
  if [ "$compiled" -eq 1 ] && [ -f "build/$f.pdf" ]; then
    out="[ARCHIVIO] $f.pdf"   # versione precedente, conservata per confronto
    cp "build/$f.pdf" "../pdf/$out" && echo "OK   $f -> pdf/$out ($(grep -c 'Overfull' build/$f.log) overfull)"
  else
    echo "ERRORE $f"; grep -A3 "^!" "build/$f.log" | head -15
    status=1
  fi
done
exit "$status"
