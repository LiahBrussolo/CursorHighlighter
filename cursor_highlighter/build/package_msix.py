#!/usr/bin/env python3
"""
Assemble the MSIX package for Cursor Highlighter.

Requires:
  - PyInstaller output at: dist/CursorHighlighter/
  - Icon assets at:        build/assets/
  - Manifest at:           build/appxmanifest.xml
  - Windows 10 SDK (for makeappx.exe): https://developer.microsoft.com/windows/downloads/windows-sdk/

Run from the cursor_highlighter/ directory:
  python build\\package_msix.py
"""

import os
import sys
import glob
import shutil
import subprocess

# ──────────────────────────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────────────────────────
BUILD_DIR          = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR           = os.path.dirname(BUILD_DIR)
DIST_DIR           = os.path.join(ROOT_DIR, 'dist')
PYINSTALLER_OUT    = os.path.join(DIST_DIR, 'CursorHighlighter')
ASSETS_DIR         = os.path.join(BUILD_DIR, 'assets')
MANIFEST_TEMPLATE  = os.path.join(BUILD_DIR, 'appxmanifest.xml')
STAGING_DIR        = os.path.join(DIST_DIR, 'msix_staging')
OUTPUT_MSIX        = os.path.join(DIST_DIR, 'CursorHighlighter.msix')


def find_makeappx() -> str | None:
    """Locate makeappx.exe from any installed Windows 10 SDK version."""
    kits_bin = r'C:\Program Files (x86)\Windows Kits\10\bin'
    if not os.path.isdir(kits_bin):
        return None
    versions = sorted(glob.glob(os.path.join(kits_bin, '10.*')), reverse=True)
    for ver_dir in versions:
        candidate = os.path.join(ver_dir, 'x64', 'makeappx.exe')
        if os.path.isfile(candidate):
            return candidate
    return None


def check_manifest_placeholders():
    """Warn if the manifest still contains placeholder values."""
    with open(MANIFEST_TEMPLATE, encoding='utf-8') as f:
        text = f.read()
    for placeholder in ('PUBLISHER_CN', 'PUBLISHER_DISPLAY_NAME', 'PACKAGE_NAME'):
        if placeholder in text:
            print(f'WARNING: appxmanifest.xml still contains placeholder "{placeholder}".')
            print('         See build/appxmanifest.xml for instructions.\n')


def main():
    # ── 1. Pre-flight checks ──────────────────────────────────────────────────
    if not os.path.isdir(PYINSTALLER_OUT):
        print(f'ERROR: PyInstaller output not found at:\n  {PYINSTALLER_OUT}')
        print('Run first:  pyinstaller build\\cursor_highlighter.spec')
        sys.exit(1)

    if not os.path.isdir(ASSETS_DIR) or not os.listdir(ASSETS_DIR):
        print(f'ERROR: Store assets not found at:\n  {ASSETS_DIR}')
        print('Run first:  python build\\create_icons.py')
        sys.exit(1)

    check_manifest_placeholders()

    # ── 2. Build staging folder ───────────────────────────────────────────────
    if os.path.isdir(STAGING_DIR):
        shutil.rmtree(STAGING_DIR)
    os.makedirs(STAGING_DIR)

    # AppxManifest.xml must be at the root of the package
    shutil.copy(MANIFEST_TEMPLATE, os.path.join(STAGING_DIR, 'AppxManifest.xml'))
    print('Copied  AppxManifest.xml')

    # Assets/
    staging_assets = os.path.join(STAGING_DIR, 'Assets')
    shutil.copytree(ASSETS_DIR, staging_assets,
                    ignore=shutil.ignore_patterns('*.ico'))  # .ico not needed inside MSIX
    print(f'Copied  Assets/  ({len(os.listdir(staging_assets))} files)')

    # CursorHighlighter/ (PyInstaller one-dir output)
    staging_app = os.path.join(STAGING_DIR, 'CursorHighlighter')
    shutil.copytree(PYINSTALLER_OUT, staging_app)
    print(f'Copied  CursorHighlighter/  ({len(os.listdir(staging_app))} files)')

    # ── 3. Pack MSIX ─────────────────────────────────────────────────────────
    makeappx = find_makeappx()
    if not makeappx:
        print('\nWARNING: makeappx.exe not found.')
        print('Install Windows 10 SDK from:')
        print('  https://developer.microsoft.com/windows/downloads/windows-sdk/')
        print(f'\nStaging folder is ready — pack manually with:')
        print(f'  makeappx.exe pack /d "{STAGING_DIR}" /p "{OUTPUT_MSIX}" /nv /o')
        return

    print(f'\nRunning makeappx: {makeappx}')
    result = subprocess.run(
        [makeappx, 'pack',
         '/d', STAGING_DIR,
         '/p', OUTPUT_MSIX,
         '/nv',   # no validation (Partner Center validates on upload)
         '/o'],   # overwrite existing .msix
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print('ERROR: makeappx failed.')
        print(result.stdout)
        print(result.stderr)
        sys.exit(1)

    size_mb = os.path.getsize(OUTPUT_MSIX) / (1024 * 1024)
    print(f'\nMSIX created: {OUTPUT_MSIX}  ({size_mb:.1f} MB)')
    print('\nNext step: upload CursorHighlighter.msix to Microsoft Partner Center.')
    print('See STORE_GUIDE.md for the full submission walkthrough.')


if __name__ == '__main__':
    main()
