#!/bin/zsh
cd "$(dirname "$0")/.."
touch "$(cat dados/lista_atual.txt)/PAUSA"
echo "PAUSADO. Nenhuma ligação nova sai até mac/retomar.sh (a ligação em curso continua)."
