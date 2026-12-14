#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-/opt/homebrew/bin/python3.11}"
"$PYTHON" scripts/doctor.py
"$PYTHON" -m venv .venv
printf '%s\n' 'Ambiente local criado. Consulte docs/INSTALLATION.md: dependências e modelos ainda não instalados.'
