#!/bin/sh
# Genera cartella e zip compatti. App, test e __init__.py restano nel repository.
set -e
cd "$(dirname "$0")"
if [ -x "progetto/.venv/Scripts/python.exe" ]; then
  exec "progetto/.venv/Scripts/python.exe" prepara_consegna.py
elif [ -x "progetto/.venv/bin/python" ]; then
  exec "progetto/.venv/bin/python" prepara_consegna.py
elif command -v python3 >/dev/null 2>&1; then
  exec python3 prepara_consegna.py
else
  exec python prepara_consegna.py
fi
