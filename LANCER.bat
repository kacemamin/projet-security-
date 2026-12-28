@echo off
cd /d "%~dp0"
echo Lancement de Silent Execution...
python main.py
if errorlevel 1 (
  echo.
  echo Impossible de lancer avec la commande python. Verifiez que Python est installe et ajoute au PATH.
  pause
)
