@echo off
cd /d "%~dp0"
echo Execution des tests automatises...
python -m unittest discover -s tests -v
echo.
pause
