@echo off
cd /d "%~dp0.."
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set /p PASTA_LISTA=<dados\lista_atual.txt
:loop
".venv\Scripts\python.exe" sistema\historico_card.py >nul 2>&1
timeout /t 60 >nul
goto loop
