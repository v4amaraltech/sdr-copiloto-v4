#!/bin/zsh
# Chrome separado (perfil próprio em ./chrome-sdr) com porta de automação 9222: WhatsApp Web + Enriquece.
cd "$(dirname "$0")/.."
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
[ -x "$CHROME" ] || { echo "[ERRO] Google Chrome não encontrado em /Applications."; exit 1; }
nohup "$CHROME" --remote-debugging-port=9222 --user-data-dir="$PWD/chrome-sdr" --no-first-run \
  "https://web.whatsapp.com" "https://app.enriqueceai.com.br/cockpit" >/dev/null 2>&1 &
echo "Chrome do SDR aberto. Na 1ª vez: leia o QR code do WhatsApp e faça login no Enriquece. Deixe a janela aberta."
