#!/bin/bash
# EraserID launcher — resolve o venv e executa a CLI.
# Chamado pelo Service Menu do Dolphin.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
CLI="$PROJECT_DIR/cli.py"

if [ ! -x "$VENV_PYTHON" ]; then
    notify-send -u critical "EraserID" "Python do venv não encontrado em $VENV_PYTHON"
    exit 1
fi

if [ ! -f "$CLI" ]; then
    notify-send -u critical "EraserID" "CLI não encontrada em $CLI"
    exit 1
fi

exec "$VENV_PYTHON" "$CLI" --gui "$@"
