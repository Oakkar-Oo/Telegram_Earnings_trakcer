#!/usr/bin/env bash
# Starts the Telegram listener using the project's virtualenv.
# Usage: ./run.sh            -> runs listener.py
#        ./run.sh app.py     -> runs any other script in the project
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "No .venv found. Create it first:"
    echo "  python3 -m venv .venv"
    echo "  .venv/bin/pip install -r requirements.txt"
    exit 1
fi

exec .venv/bin/python "${1:-listener.py}"
