#!/bin/bash
# Instala o Service Menu do EraserID para o Dolphin (KDE).
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"  # o script fica em packaging/linux
TEMPLATE="$SCRIPT_DIR/eraserid-servicemenu.desktop"
TARGET_DIR="$HOME/.local/share/kio/servicemenus"
TARGET_FILE="$TARGET_DIR/EraserID.desktop"

if [ ! -f "$TEMPLATE" ]; then
    echo "Erro: template não encontrado em $TEMPLATE"
    exit 1
fi

echo "Instalando Service Menu do EraserID para o Dolphin..."

mkdir -p "$TARGET_DIR"

sed "s|__PROJECT_DIR__|$PROJECT_DIR|g" "$TEMPLATE" > "$TARGET_FILE"
chmod +x "$PROJECT_DIR/scripts/eraserid-launcher.sh"

if command -v kbuildsycoca6 &>/dev/null; then
    kbuildsycoca6 2>/dev/null || true
fi

echo "Service Menu instalado com sucesso."
echo "Reinicie o Dolphin se estiver aberto."
