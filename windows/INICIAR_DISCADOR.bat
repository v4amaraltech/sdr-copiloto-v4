@echo off
chcp 65001 >nul
cd /d "%~dp0.."
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set PY="%~dp0.venv\Scripts\python.exe"
if not exist %PY% (echo Rode o INSTALAR.bat primeiro. & pause & exit /b 1)
set NOME=%~1
if "%NOME%"=="" (
  echo Listas disponiveis:
  dir /b /ad listas
  set /p NOME=Nome da pasta da lista: 
)
set PASTA_LISTA=%~dp0listas\%NOME%
if not exist "%PASTA_LISTA%\fila_completa.csv" (echo [ERRO] Falta listas\%NOME%\fila_completa.csv & pause & exit /b 1)
set APARTIR=%~2
if "%APARTIR%"=="" set APARTIR=0
echo %PASTA_LISTA%> dados\lista_atual.txt

rem Pausado ate o SDR confirmar que o card esta aberto (regra: nunca ligar sem o card na tela)
type nul > "%PASTA_LISTA%\PAUSA"
copy /y sistema\v4_logo.png "%PASTA_LISTA%\" >nul
for %%F in (nao_ligar.txt numero_errado.txt) do if not exist "%PASTA_LISTA%\%%F" type nul > "%PASTA_LISTA%\%%F"
if not exist "%PASTA_LISTA%\obs_card.json" echo {}> "%PASTA_LISTA%\obs_card.json"
if not exist "%PASTA_LISTA%\retornos.csv" echo linha,hora,feito> "%PASTA_LISTA%\retornos.csv"

rem Encerra o que estiver rodando de outra lista (nunca 2 discadores no mesmo ramal)
taskkill /fi "WINDOWTITLE eq SDR-discador*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-card*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-transcricao*" /t /f >nul 2>nul
taskkill /fi "WINDOWTITLE eq SDR-historico*" /t /f >nul 2>nul

start "SDR-card" /min %PY% -m http.server 8765 --directory "%PASTA_LISTA%"
start "SDR-transcricao" /min cmd /c windows\_loop_transcrever.bat
start "SDR-historico" /min cmd /c windows\_loop_historico.bat
start "SDR-discador" /min cmd /c windows\_rodar_discador.bat %APARTIR%
timeout /t 4 >nul
start "" http://localhost:8765/card.html
echo.
echo O card abriu no navegador? Confira e aperte qualquer tecla para LIBERAR as ligacoes.
pause >nul
del "%PASTA_LISTA%\PAUSA"
echo Discador LIGADO na lista %NOME%. Atenda o ramal. Para pausar: PAUSAR.bat
timeout /t 5 >nul
