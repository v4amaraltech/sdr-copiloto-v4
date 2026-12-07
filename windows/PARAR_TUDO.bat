@echo off
cd /d "%~dp0.."
set /p LISTA=<dados\lista_atual.txt
type nul > "%LISTA%\PAUSA"
taskkill /fi "WINDOWTITLE eq SDR-discador*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-card*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-transcricao*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-historico*" /t /f >nul 2>nul
echo Tudo parado (discador, card e transcricao). Para voltar: INICIAR_DISCADOR.bat
timeout /t 4 >nul
