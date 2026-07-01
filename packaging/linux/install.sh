#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
DESKTOP_FILE="$PROJECT_DIR/eraserid.desktop"
TARGET_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/256x256/apps"

echo "Instalando EraserID..."

mkdir -p "$TARGET_DIR"
mkdir -p "$ICON_DIR"

cp "$DESKTOP_FILE" "$TARGET_DIR/eraserid.desktop"
cp "$PROJECT_DIR/resources/icon256.png" "$ICON_DIR/eraserid.png"

update-desktop-database "$TARGET_DIR" 2>/dev/null || true

echo "EraserID instalado com sucesso."
echo "O atalho está disponível no menu de aplicativos."
