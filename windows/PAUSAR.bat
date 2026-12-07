@echo off
cd /d "%~dp0.."
set /p LISTA=<dados\lista_atual.txt
type nul > "%LISTA%\PAUSA"
echo PAUSADO. Nenhuma ligacao nova sai ate o RETOMAR.bat (a ligacao em curso continua).
timeout /t 3 >nul
