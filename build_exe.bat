@echo off
rem ============================================================
rem  Word Ultra V2 - Compilation de l'executable Windows
rem  Produit : dist\WordUltraV2.exe (fichier unique)
rem ============================================================
title Word Ultra V2 - Compilation
where python >nul 2>nul
if errorlevel 1 (
    echo Python n'est pas installe ou absent du PATH.
    echo Installez Python depuis https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Installation de PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 goto :erreur

echo [2/3] Nettoyage des precedentes compilations...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist WordUltraV2.spec del /q WordUltraV2.spec

echo [3/3] Compilation (patience, 2 a 5 minutes)...
cd /d "%~dp0"
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "WordUltraV2" ^
    --hidden-import "PySide6.QtPrintSupport" ^
    --collect-submodules "word_ultra" ^
    "%~dp0run.py"
if errorlevel 1 goto :erreur

echo.
echo ============================================================
echo  Compilation terminee : dist\WordUltraV2.exe
echo  Vous pouvez copier ce fichier ou vous voulez.
echo ============================================================
pause
exit /b 0

:erreur
echo.
echo ERREUR : la compilation a echoue. Consultez les messages ci-dessus.
pause
exit /b 1
