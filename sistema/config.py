"""Lê o .env da raiz do kit (SDR-V4-Windows\.env). Nada de token ou ID fica escrito nos scripts."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ENV = Path(os.environ.get("API4COM_ENV") or RAIZ / ".env")


def env(chave, padrao=""):
    if os.environ.get(chave):
        return os.environ[chave]
    try:
        for l in ENV.read_text(encoding="utf-8").splitlines():
            if l.strip().startswith(chave + "="):
                return l.split("=", 1)[1].strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return padrao


def pasta_lista():
    """Pasta da lista em uso (resultados, card, retornos...). Vem do PASTA_LISTA ou de dados\\lista_atual.txt."""
    p = os.environ.get("PASTA_LISTA")
    atual = RAIZ / "dados" / "lista_atual.txt"
    if not p and atual.exists():
        p = atual.read_text(encoding="utf-8").strip()
    return Path(p).resolve() if p else None
