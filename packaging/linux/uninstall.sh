#!/bin/bash
set -e

TARGET_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

echo "Desinstalando EraserID..."

rm -f "$TARGET_DIR/eraserid.desktop"
rm -f "$ICON_DIR/eraserid.png"

update-desktop-database "$TARGET_DIR" 2>/dev/null || true

echo "EraserID desinstalado com sucesso."
