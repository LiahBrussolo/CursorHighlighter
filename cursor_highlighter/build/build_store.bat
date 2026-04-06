@echo off
setlocal enabledelayedexpansion

:: Run from the cursor_highlighter\ directory (one level up from build\)
cd /d "%~dp0.."

echo.
echo ============================================================
echo   Cursor Highlighter  --  Microsoft Store Build
echo ============================================================
echo.

:: ── Step 1: Install Python build dependencies ────────────────────────────────
echo [1/4] Installing build dependencies...
pip install --quiet pillow pyinstaller
if errorlevel 1 (
    echo ERROR: pip install failed. Is Python in your PATH?
    exit /b 1
)
echo       Done.
echo.

:: ── Step 2: Generate Store icon assets ──────────────────────────────────────
echo [2/4] Generating Store assets ^(icons, splash^)...
python build\create_icons.py
if errorlevel 1 (
    echo ERROR: create_icons.py failed.
    exit /b 1
)
echo.

:: ── Step 3: Build standalone executable with PyInstaller ────────────────────
echo [3/4] Building executable with PyInstaller...
pyinstaller build\cursor_highlighter.spec --distpath dist --workpath build\work --noconfirm
if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    exit /b 1
)
echo.

:: ── Step 4: Assemble and pack the MSIX ──────────────────────────────────────
echo [4/4] Packaging MSIX...
python build\package_msix.py
if errorlevel 1 (
    echo ERROR: MSIX packaging failed.
    exit /b 1
)

echo.
echo ============================================================
echo   Build complete!
echo   Output: dist\CursorHighlighter.msix
echo   Next:   Follow STORE_GUIDE.md to submit to Partner Center
echo ============================================================
echo.
pause
