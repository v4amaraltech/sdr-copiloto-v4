#!/bin/zsh
cd "$(dirname "$0")/.."
touch "$(cat dados/lista_atual.txt)/PAUSA" 2>/dev/null
pkill -f "sistema/discador_api4com.py"; pkill -f "http.server 8765"; pkill -f "_loop_transcrever"; pkill -f "_loop_historico"
echo "Tudo parado (discador, card e transcrição). Para voltar: mac/iniciar_discador.sh <lista>"
