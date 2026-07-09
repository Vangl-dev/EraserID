#!/bin/bash
# Script de conveniência para executar EraserID no ambiente correto (Ubuntu distrobox)
# Uso: ./run-dev.sh

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Iniciando EraserID no ambiente Ubuntu (distrobox)..."
echo ""

# Verificar se distrobox está disponível
if ! command -v distrobox &> /dev/null; then
    echo "Erro: distrobox não encontrado."
    echo "Execute manualmente: distrobox enter Ubuntu"
    echo "Depois: cd $PROJECT_DIR && source .venv/bin/activate && python main.py"
    exit 1
fi

# Verificar se o container Ubuntu está rodando
if ! distrobox list | grep -q "Ubuntu.*Up"; then
    echo "Iniciando container Ubuntu..."
    distrobox enter Ubuntu -- echo "Container Ubuntu iniciado"
fi

# Executar a aplicação no container Ubuntu
distrobox enter Ubuntu -- bash -c "cd '$PROJECT_DIR' && source .venv/bin/activate && python main.py"
