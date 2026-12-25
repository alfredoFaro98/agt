#!/bin/sh
# Compila il report del progetto AGT, versione inglese e italiana insieme
# (vanno sempre aggiornate insieme, come per CCN+ nei progetti NAI).
#   sh compila.sh                 -> Report_AGT e Report_AGT_IT
#   sh compila.sh Report_AGT       -> solo una
# PDF finali -> ../pdf/ con il prefisso [CONSEGNA]; file intermedi -> build/
export PATH="$LOCALAPPDATA/Programs/MiKTeX/miktex/bin/x64:$PATH"
cd "$(dirname "$0")"
mkdir -p build ../pdf
status=0
files="$@"; [ -z "$files" ] && files="Report_AGT Report_AGT_IT"
for f in $files; do
  f=${f%.tex}
  compiled=1
  for i in 1 2 3; do   # tre passate: indice, riferimenti e copertina si assestano
    if ! pdflatex -interaction=nonstopmode -halt-on-error -output-directory=build "$f.tex" > "build/$f.console" 2>&1; then
      compiled=0
      break
    fi
  done
  if [ "$compiled" -eq 1 ] && [ -f "build/$f.pdf" ]; then
    out="[CONSEGNA] $f.pdf"   # il report è un PDF da consegnare
    cp "build/$f.pdf" "../pdf/$out" && echo "OK   $f -> pdf/$out ($(grep -c 'Overfull' build/$f.log) overfull)"
  else
    echo "ERRORE $f"; grep -A3 "^!" "build/$f.log" | head -15
    status=1
  fi
done
exit "$status"
