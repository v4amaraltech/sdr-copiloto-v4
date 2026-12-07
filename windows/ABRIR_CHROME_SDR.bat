@echo off
chcp 65001 >nul
cd /d "%~dp0.."
rem Chrome separado (perfil proprio) com porta de automacao 9222: WhatsApp Web + Enriquece.
set CHROME=
for %%P in ("%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" "%LocalAppData%\Google\Chrome\Application\chrome.exe") do if exist %%P set CHROME=%%P
if not defined CHROME (echo [ERRO] Google Chrome nao encontrado. Instale o Chrome. & pause & exit /b 1)
start "" %CHROME% --remote-debugging-port=9222 --user-data-dir="%CD%\chrome-sdr" --no-first-run "https://web.whatsapp.com" "https://app.enriqueceai.com.br/cockpit"
echo Chrome do SDR aberto. Na 1a vez: leia o QR code do WhatsApp e faca login no Enriquece.
echo Deixe essa janela aberta (pode minimizar) enquanto trabalha.
timeout /t 4 >nul
