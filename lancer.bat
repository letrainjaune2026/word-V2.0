@echo off
rem ============================================================
rem  Word Ultra V2 - Lancement depuis les sources
rem ============================================================
title Word Ultra V2
where python >nul 2>nul
if errorlevel 1 (
    echo Python n'est pas installe ou absent du PATH.
    echo Installez Python depuis https://www.python.org/downloads/
    pause
    exit /b 1
)
python -c "import PySide6" 2>nul
if errorlevel 1 (
    echo Premiere execution : installation des dependances...
    python -m pip install --upgrade pip
    python -m pip install -r "%~dp0requirements.txt"
)
cd /d "%~dp0"
python -m word_ultra
if errorlevel 1 pause
