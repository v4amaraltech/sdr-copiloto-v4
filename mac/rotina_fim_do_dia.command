#!/bin/zsh
# Rotina das 19h (agendar no launchd ou rodar à mão): vincula as ligações no Enriquece, atualiza o histórico
# e gera o painel do dia em dados/painel/AAAA-MM-DD.md (base do relatório diário).
cd "$(dirname "$0")/.."
PY=.venv/bin/python
export PASTA_LISTA="$(cat dados/lista_atual.txt 2>/dev/null)"
DIA=$(date +%Y-%m-%d)
mkdir -p dados/painel
echo "=== $(date) ===" >> dados/painel/rotina.log
$PY sistema/enriquece.py vincular >> dados/painel/rotina.log 2>&1
$PY sistema/historico.py atualizar >> dados/painel/rotina.log 2>&1
$PY sistema/painel_diario.py "$DIA" >> dados/painel/rotina.log 2>&1
# Opcional: enviar ao Google Drive com o Claude Code (defina DRIVE_PASTA_ID no .env):
# claude -p "Leia dados/painel/$DIA.md e crie no Google Drive (pasta <DRIVE_PASTA_ID>) o arquivo painel-$DIA." --allowedTools "Read,mcp__claude_ai_Google_Drive__create_file"
