#!/bin/zsh
# Uso: mac/iniciar_discador.sh <nome-da-lista> [a_partir]
# Abre o card, começa PAUSADO e só libera as ligações depois que você confirmar que o card está na tela.
cd "$(dirname "$0")/.."
RAIZ="$PWD"; PY="$RAIZ/.venv/bin/python"
[ -x "$PY" ] || { echo "Rode mac/instalar.sh primeiro."; exit 1; }
NOME="$1"; [ -z "$NOME" ] && { echo "Listas:"; ls listas; read "NOME?Nome da pasta da lista: "; }
LISTA="$RAIZ/listas/$NOME"
[ -f "$LISTA/fila_completa.csv" ] || { echo "[ERRO] Falta listas/$NOME/fila_completa.csv"; exit 1; }
APARTIR="${2:-0}"
mkdir -p dados; echo "$LISTA" > dados/lista_atual.txt
touch "$LISTA/PAUSA"
cp sistema/v4_logo.png "$LISTA/"
for f in nao_ligar.txt numero_errado.txt; do [ -f "$LISTA/$f" ] || touch "$LISTA/$f"; done
[ -f "$LISTA/obs_card.json" ] || echo '{}' > "$LISTA/obs_card.json"
[ -f "$LISTA/retornos.csv" ] || echo 'linha,hora,feito' > "$LISTA/retornos.csv"
# nunca 2 discadores no mesmo ramal
pkill -f "sistema/discador_api4com.py" 2>/dev/null; pkill -f "http.server 8765" 2>/dev/null; pkill -f "_loop_transcrever" 2>/dev/null; pkill -f "_loop_historico" 2>/dev/null
export PASTA_LISTA="$LISTA"
nohup "$PY" -m http.server 8765 --directory "$LISTA" >/dev/null 2>&1 &
nohup zsh -c "while true; do '$PY' sistema/transcrever.py >> '$LISTA/transcricao_log.txt' 2>&1; sleep 20; done # _loop_transcrever" >/dev/null 2>&1 &
nohup zsh -c "while true; do '$PY' sistema/historico_card.py >/dev/null 2>&1; sleep 60; done # _loop_historico" >/dev/null 2>&1 &
nohup "$PY" -u sistema/discador_api4com.py "$LISTA/fila_completa.csv" --tentativas 3 --a-partir "$APARTIR" >> "$LISTA/discador_log.txt" 2>&1 &
sleep 4; open "http://localhost:8765/card.html"
read "?O card abriu no navegador? Confira e aperte ENTER para LIBERAR as ligações."
rm -f "$LISTA/PAUSA"
echo "Discador LIGADO na lista $NOME. Atenda o ramal. Para pausar: mac/pausar.sh"
