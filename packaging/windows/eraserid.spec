# -*- mode: python ; coding: utf-8 -*-

import os
import platform

block_cipher = None

# Detecta o diretório do spec e sobe dois níveis para o raiz do projeto
# Funciona tanto no Linux quanto no Windows
SPEC_DIR = os.path.dirname(os.path.abspath(os.path.join(os.getcwd(), 'eraserid.spec')))
PROJECT_ROOT = os.path.abspath(os.path.join(SPEC_DIR, '..', '..'))

# Ícone: usa .ico no Windows, .png no Linux/macOS
icon_ext = '.ico' if platform.system() == 'Windows' else '.png'
icon_path = os.path.join(PROJECT_ROOT, 'resources', f'icon{icon_ext}')

# Se não existir .ico, usa .png (PyInstaller converte automaticamente no Windows)
if not os.path.exists(icon_path):
    icon_path = os.path.join(PROJECT_ROOT, 'resources', 'icon.png')

a = Analysis(
    [os.path.join(PROJECT_ROOT, 'main.py')],
    pathex=[PROJECT_ROOT],
    binaries=[],
    datas=[
        (os.path.join(PROJECT_ROOT, 'resources', 'icon.png'), 'resources'),
        (os.path.join(PROJECT_ROOT, 'resources', 'icon256.png'), 'resources'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'yaml',
        'fitz',
        'markitdown',
        'mammoth',
        'lxml.etree',
        'bs4',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='EraserID',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='EraserID',
)
