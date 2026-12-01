@echo off
rem ============================================================
rem  Word Ultra V2 - Installation (dependencies + raccourcis)
rem  A executer avec un double-clic sous Windows 10/11.
rem ============================================================
title Word Ultra V2 - Installation
echo ============================================================
echo   Installation de Word Ultra V2
echo ============================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou absent du PATH.
    echo.
    echo 1. Telechargez Python 3.10 ou plus recent sur :
    echo    https://www.python.org/downloads/windows/
    echo 2. Pendant l'installation, cochez "Add Python to PATH".
    echo 3. Relancez ce fichier installer.bat
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYVER=%%i
echo Python detecte : %PYVER%
echo.

echo [1/3] Installation des dependances (PySide6, python-docx)...
python -m pip install --upgrade pip
python -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo [ERREUR] Echec de l'installation des dependances.
    pause
    exit /b 1
)
echo.

echo [2/3] Test de l'application...
cd /d "%~dp0"
python -c "from word_ultra.main_window import MainWindow; print('OK')"
if errorlevel 1 (
    echo [ERREUR] L'application ne demarre pas correctement.
    pause
    exit /b 1
)
echo.

echo [3/3] Creation des raccourcis...
set "TARGET=wscript.exe"
set "LAUNCHER=%~dp0lancer.bat"
set "VBS=%TEMP%\wu_shortcut.vbs"

del /q "%USERPROFILE%\Desktop\Word Ultra V2.lnk" 2>nul
(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%USERPROFILE%\Desktop\Word Ultra V2.lnk"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "%LAUNCHER%"
    echo oLink.WorkingDirectory = "%~dp0"
    echo oLink.Description = "Word Ultra V2 - Traitement de texte"
    echo oLink.Save
) > "%VBS%"
%TARGET% "%VBS%" 2>nul
del /q "%VBS%" 2>nul
if exist "%USERPROFILE%\Desktop\Word Ultra V2.lnk" (
    echo Raccourci cree sur le Bureau.
) else (
    echo Raccourci non cree ^(vous pouvez lancer Word Ultra V2 avec lancer.bat^).
)
echo.
echo ============================================================
echo   Installation terminee !
echo   - Pour lancer : double-cliquez sur lancer.bat
echo     ou sur le raccourci "Word Ultra V2" du Bureau.
echo   - Pour creer un .exe autonome : lancez build_exe.bat
echo ============================================================
pause
