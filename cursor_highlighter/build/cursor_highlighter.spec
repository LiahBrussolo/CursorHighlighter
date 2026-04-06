# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Cursor Highlighter
# Run from the cursor_highlighter/ directory:
#   pyinstaller build\cursor_highlighter.spec

import sys
import os

block_cipher = None

a = Analysis(
    [os.path.join('..', 'main.py')],
    pathex=['..'],
    binaries=[],
    datas=[],
    hiddenimports=[
        # pywin32
        'win32api',
        'win32con',
        'win32gui',
        'win32event',
        'win32process',
        'pywintypes',
        # pynput Windows backend
        'pynput.mouse._win32',
        'pynput.keyboard._win32',
        'pynput._util.win32',
        'pynput._util.win32_vks',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas'],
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
    name='CursorHighlighter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,           # no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join('build', 'assets', 'icon.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CursorHighlighter',
)
