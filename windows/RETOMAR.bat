@echo off
cd /d "%~dp0.."
set /p LISTA=<dados\lista_atual.txt
start "" http://localhost:8765/card.html
echo Card aberto. Aperte qualquer tecla para retomar as ligacoes.
pause >nul
del "%LISTA%\PAUSA" 2>nul
echo RETOMADO.
timeout /t 3 >nul
