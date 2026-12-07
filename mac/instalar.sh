#!/bin/zsh
# SDR V4 - instalação no Mac (rodar 1 vez): cria o .venv, instala dependências e baixa o modelo de transcrição.
cd "$(dirname "$0")/.."
command -v python3 >/dev/null || { echo "[ERRO] Instale o Python 3.11+ (python.org ou brew install python)."; exit 1; }
[ -x .venv/bin/python ] || python3 -m venv .venv || { echo "[ERRO] falha ao criar .venv"; exit 1; }
.venv/bin/python -m pip install --upgrade pip >/dev/null
.venv/bin/python -m pip install -r sistema/requirements.txt || { echo "[ERRO] falha no pip"; exit 1; }
[ -f .env ] || { cp .env.example .env; echo "Criado o arquivo .env: preencha token, ramal e seu nome."; }
mkdir -p dados
echo "Baixando o modelo de transcrição (1ª vez, ~500 MB)..."
.venv/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8'); print('modelo OK')"
echo
echo "Instalação concluída. Próximos passos:"
echo "  1) Preencha o .env (API4COM_TOKEN, RAMAL, ENRIQUECE_ANON, seu nome)."
echo "  2) Rode mac/abrir_chrome_sdr.sh e faça login no WhatsApp Web e no Enriquece."
echo "  3) No Claude Code, nesta pasta: \"leia o CLAUDE.md e configure o sistema comigo\"."
