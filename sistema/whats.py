#!/usr/bin/env python3
"""WhatsApp Web pelo Chrome de automação (aberto pelo ABRIR_CHROME_SDR.bat).

Uso:
  python whats.py ler 5547999999999 [n=20]               # últimas n mensagens (texto, áudio, imagem, documento)
  python whats.py enviar 5547999999999 "balão 1" "balão 2" "balão 3"   # cada argumento vira uma mensagem separada
  python whats.py enviar 5547999999999 --arquivo msg.txt # arquivo UTF-8; uma linha só com --- separa os balões

Formato que funciona (aprovado pelo SDR): até 3 balões curtos (2-3 linhas cada), em vez de um textão.
  1) saudação + quem você é + contexto da ligação;  2) UMA dor + UM case com link (o WhatsApp mostra a prévia);
  3) a pergunta (30 min, melhor dia e horário). Sem lista com tracinho. O e-mail é que leva a análise completa.

Regras (aprendidas no uso real):
- ANTES de enviar, LER a conversa e conferir se a mensagem faz sentido com o histórico. O envio é recusado
  se a conversa daquele número não foi lida nos últimos 15 minutos.
- A mensagem é COLADA (evento de colar), e não digitada: digitar juntava todas as linhas numa só.
- O envio só acontece depois que o cabeçalho da conversa mostra o número certo e a caixa de texto existe.
"""
import json, sys, time
from pathlib import Path

import chrome_cdp as C

PASTA = Path(__file__).resolve().parent
LIDOS = PASTA.parent / "dados" / ".whats_lidos.json"
LIDOS.parent.mkdir(exist_ok=True)

LER_JS = r'''(function(n){const h=(document.querySelector("#main header")||{}).innerText||"";
const out=[];for(const r of document.querySelectorAll("#main [role=row]")){
 const eu=!!r.querySelector(".message-out")||!!r.querySelector("[aria-label='Você:']");
 const t=r.querySelector("[data-pre-plain-text]");const pre=t?t.getAttribute("data-pre-plain-text"):"";
 let tipo=[];if(r.querySelector("[data-icon*=audio],[data-icon*=ptt]"))tipo.push("[áudio]");
 if(r.querySelector("[data-icon*=document]"))tipo.push("[documento]");
 if(!t&&r.querySelector("img"))tipo.push("[imagem]");
 const lida=r.querySelector("[aria-label*=Lida]")?" (lida)":"";
 out.push((eu?"EU ":"LEAD ")+pre+tipo.join("")+" "+(t?t.innerText:r.innerText).replace(/\n+/g," ").slice(0,500)+lida)}
return "CONVERSA: "+h.split("\n").join(" ")+" ("+out.length+" linhas)\n"+out.slice(-n).join("\n")})(%d)'''

COLAR_JS = r'''(function(msg){
// "\n\n" colado vira 3 linhas em branco no WhatsApp: colapsa para "\n". Mensagem longa: espera o texto entrar antes de enviar.
msg=msg.replace(/\n{2,}/g,"\n");const box=document.querySelector('footer [contenteditable="true"]');
if(!box)return "SEM_CAIXA";box.focus();const dt=new DataTransfer();dt.setData("text/plain",msg);
box.dispatchEvent(new ClipboardEvent("paste",{clipboardData:dt,bubbles:true,cancelable:true}));
const alvo=msg.replace(/\s+/g,"").slice(-15);let n=0;
const tenta=()=>{n++;const txt=(box.innerText||"").replace(/\s+/g,"");
const b=document.querySelector('footer button[aria-label="Enviar"], footer button[aria-label="Send"], footer [data-icon="send"], footer [data-icon="wds-ic-send-filled"]');
if(txt.endsWith(alvo)&&b){(b.closest("button")||b).click();return}if(n<20)setTimeout(tenta,500)};
setTimeout(tenta,800);return "COLADO"})(%s)'''


def aba_whats():
    t = C.achar("web.whatsapp.com")
    if not t:
        C.abrir_aba("https://web.whatsapp.com")
        time.sleep(8)
        t = C.achar("web.whatsapp.com")
    if not t:
        sys.exit("Não achei o WhatsApp Web. Abra o ABRIR_CHROME_SDR.bat e leia o QR code uma vez.")
    return t


def abrir_conversa(aba, num):
    """Só devolve OK quando a página RECARREGOU e a conversa certa está na tela.
    (Erro real: a conversa anterior ainda estava aberta e a mensagem foi parar no lead errado.)"""
    C.avaliar(aba, "window.__sdrVelho=1")
    C.navegar(aba, f"https://web.whatsapp.com/send?phone={num}")
    for _ in range(20):
        time.sleep(2)
        try:
            if not C.avaliar(aba, "window.__sdrVelho===undefined"):
                continue
            cab = "".join(ch for ch in (C.avaliar(aba, '(document.querySelector("#main header")||{}).innerText||""') or "") if ch.isdigit())
            caixa = C.avaliar(aba, '!!document.querySelector(\'footer [contenteditable="true"]\')')
            invalido = C.avaliar(aba, 'document.body.innerText.includes("não está no WhatsApp")||document.body.innerText.includes("inválido")')
        except Exception:
            continue
        if invalido:
            return "SEM_WHATSAPP"
        if caixa and (num[-8:] in cab or not cab[:6]):  # contato salvo mostra o nome, não o número
            time.sleep(2)
            return "OK"
    return "NAO_CARREGOU"


def lidos():
    return json.loads(LIDOS.read_text(encoding="utf-8")) if LIDOS.exists() else {}


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    cmd, num = a[0], "".join(c for c in a[1] if c.isdigit())
    if not num.startswith("55"):
        num = "55" + num.lstrip("0")
    aba = aba_whats()
    if cmd == "ler":
        st = abrir_conversa(aba, num)
        if st != "OK":
            sys.exit(st)
        print(C.avaliar(aba, LER_JS % (int(a[2]) if len(a) > 2 else 20)))
        l = lidos(); l[num] = time.time(); LIDOS.write_text(json.dumps(l), encoding="utf-8")
    elif cmd == "enviar":
        if time.time() - lidos().get(num, 0) > 900:
            sys.exit(f"RECUSADO: leia a conversa antes (python whats.py ler {num}) e confira se a mensagem faz sentido.")
        if a[2] == "--arquivo":
            baloes = Path(a[3]).read_text(encoding="utf-8").split("\n---\n")
        else:
            baloes = a[2:]
        baloes = [m.strip() for m in baloes if m.strip()]  # cada item = 1 balão (mensagem separada)
        if not baloes:
            sys.exit("Nada para enviar.")
        st = abrir_conversa(aba, num)
        if st != "OK":
            sys.exit(f"FALHOU: {st}")
        norm = lambda x: "".join(x.split())
        for i, msg in enumerate(baloes, 1):
            r = C.avaliar(aba, COLAR_JS % json.dumps(msg))
            if r != "COLADO":
                sys.exit(f"FALHOU no balão {i}/{len(baloes)}: {r}")
            time.sleep(3 + min(len(msg) // 100, 6))  # espera o balão sair antes do próximo
            ult = C.avaliar(aba, '[...document.querySelectorAll("[data-pre-plain-text]")].slice(-3).map(e=>e.innerText).join(" ")') or ""
            ok = norm(msg)[:40] in norm(ult) or norm(msg)[-40:] in norm(ult)  # link com prévia muda o começo do texto
            print(f"BALÃO {i}/{len(baloes)} " + ("ENVIADO_OK" if ok else "CONFERIR: " + ult[-120:]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    try:
        main()
    except C.SemChrome as e:
        sys.exit(str(e))
