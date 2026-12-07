#!/bin/zsh
cd "$(dirname "$0")/.."
open "http://localhost:8765/card.html"
read "?Card aberto. Aperte ENTER para retomar as ligações."
rm -f "$(cat dados/lista_atual.txt)/PAUSA"; echo "RETOMADO."
