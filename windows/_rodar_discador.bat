@echo off
cd /d "%~dp0.."
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set /p PASTA_LISTA=<dados\lista_atual.txt
set APARTIR=%1
if "%APARTIR%"=="" set APARTIR=0
".venv\Scripts\python.exe" -u sistema\discador_api4com.py "%PASTA_LISTA%\fila_completa.csv" --tentativas 3 --a-partir %APARTIR% >> "%PASTA_LISTA%\discador_log.txt" 2>&1
