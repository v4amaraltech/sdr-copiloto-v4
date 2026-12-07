@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo ============================================
echo   SDR V4 - instalacao (rodar 1 vez)
echo ============================================
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo [ERRO] Python nao encontrado. Instale o Python 3.11+ em https://www.python.org/downloads/
  echo        Na instalacao, marque "Add python.exe to PATH". Depois rode este arquivo de novo.
  pause & exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Criando ambiente Python...
  %PY% -m venv .venv || (echo [ERRO] falha ao criar .venv & pause & exit /b 1)
)
echo Instalando dependencias (pode levar alguns minutos)...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
".venv\Scripts\python.exe" -m pip install -r sistema\requirements.txt || (echo [ERRO] falha no pip & pause & exit /b 1)
if not exist ".env" copy ".env.example" ".env" >nul && echo Criado o arquivo .env - preencha token e ramal.
if not exist "dados" mkdir dados
echo.
echo Baixando o modelo de transcricao (1a vez, ~500 MB)...
".venv\Scripts\python.exe" -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8'); print('modelo OK')"
echo.
echo Instalacao concluida. Proximos passos:
echo   1) Abra o arquivo .env no Bloco de Notas e preencha API4COM_TOKEN, RAMAL e seu nome.
echo   2) Rode ABRIR_CHROME_SDR.bat e faca login no WhatsApp Web e no Enriquece.
echo   3) No Claude Code, nesta pasta, diga: "leia o CLAUDE.md e configure o sistema comigo".
pause
