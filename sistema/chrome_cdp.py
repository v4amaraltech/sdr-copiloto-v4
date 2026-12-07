#!/usr/bin/env python3
"""Controle do Chrome pelo DevTools (porta 9222). Funciona no Windows e no Mac.

Substitui o AppleScript do kit para Mac: o WhatsApp Web e o Enriquece rodam numa janela do Chrome
aberta pelo ABRIR_CHROME_SDR.bat, com perfil próprio (pasta chrome-sdr), e os scripts conversam com ela por aqui.

Regra: este módulo NUNCA rouba o foco da tela do SDR. Ele não traz a janela para frente e só abre aba
quando o script pede explicitamente (abrir_aba).
"""
import json, os, urllib.request

PORTA = int(os.environ.get("CHROME_PORTA", "9222"))
URL = f"http://127.0.0.1:{PORTA}"


class SemChrome(Exception):
    pass


def _get(caminho, metodo="GET"):
    try:
        req = urllib.request.Request(URL + caminho, method=metodo)
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        raise SemChrome("Chrome de automação fechado. Abra pelo ABRIR_CHROME_SDR.bat e faça login no WhatsApp/Enriquece.") from e


def abas():
    return [t for t in _get("/json") if t.get("type") == "page"]


def achar(trecho_url):
    for t in abas():
        if trecho_url in t.get("url", ""):
            return t
    return None


def abrir_aba(url):
    return _get("/json/new?" + url, metodo="PUT")


def _ws(aba):
    import websocket  # pacote websocket-client (instalado pelo INSTALAR.bat)
    return websocket.create_connection(aba["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)


def avaliar(aba, js, esperar_promise=False):
    """Roda JavaScript na aba e devolve o valor (string, número, bool, lista ou dict)."""
    ws = _ws(aba)
    try:
        ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate",
                            "params": {"expression": js, "returnByValue": True, "awaitPromise": esperar_promise}}))
        while True:
            m = json.loads(ws.recv())
            if m.get("id") == 1:
                r = m.get("result", {})
                if "exceptionDetails" in r:
                    raise RuntimeError(r["exceptionDetails"].get("text", "erro de JavaScript"))
                return r.get("result", {}).get("value")
    finally:
        ws.close()


def navegar(aba, url):
    ws = _ws(aba)
    try:
        ws.send(json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": url}}))
        while json.loads(ws.recv()).get("id") != 1:
            pass
    finally:
        ws.close()


if __name__ == "__main__":
    try:
        for t in abas():
            print(t["id"][:8], t.get("url", "")[:90])
    except SemChrome as e:
        print(e)
