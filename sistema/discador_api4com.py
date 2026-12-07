#!/usr/bin/env python3
"""Discador V4 via API4COM (click-to-call no ramal do SDR).

Uso:
  python3 discador_api4com.py fila.csv            # fila: linha,nome,telefone
  python3 discador_api4com.py fila.csv --tentativas 3

- Nunca desliga ligação (não usa /hangup): quem atendeu fica com o SDR.
- Configuração no arquivo .env desta pasta (ou API4COM_ENV=<caminho>): API4COM_TOKEN=... e RAMAL=...
- Grava cada tentativa em resultados.csv (linha,nome,telefone,tentativa,call_id,http,duracao,hangup_cause,hora).
- Lead atendido (duração >= LIMITE_ATENDIDA s) não recebe nova tentativa.
"""
import csv, json, sys, time, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timedelta
from pathlib import Path

ENV = Path(__import__("os").environ.get("API4COM_ENV") or Path(__file__).resolve().parent.parent / ".env")  # .env na raiz do kit
BASE = "https://api.api4com.com/api/v1"
import os
def _env(chave):
    try:
        for l in ENV.read_text(encoding="utf-8").splitlines():
            if l.startswith(chave + "="):
                return l.split("=", 1)[1].strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return ""
RAMAL = os.environ.get("RAMAL") or _env("RAMAL")  # cada SDR usa o seu ramal
if not RAMAL:
    raise SystemExit("Defina o seu ramal: RAMAL=<ramal> no .env ou na linha de comando")
LIMITE_ATENDIDA = 15  # s de conversa para considerar atendida
PASTA = Path(os.environ.get("PASTA_LISTA") or Path(__file__).resolve().parent).resolve()  # pasta da lista (resultados, card, retornos...)
RESULTADOS = PASTA / "resultados.csv"
CARD = PASTA / "card_atual.html"
PAUSA_CARD = 0  # s para o SDR ler o card antes de discar
import html as _h, subprocess, re

PERGUNTAS = {
    "Sem interesse": "{n}, parece que da última vez não era o momento. O que mudou por aí desde então?",
    "Nunca respondeu": "{n}, você deixou seu contato com a V4 um tempo atrás. O que estava buscando resolver no marketing naquela época?",
    "Deixou de responder": "{n}, parece que a conversa com a V4 ficou parada no meio do caminho. Seria um problema retomarmos em 2 minutos?",
    "Sem budget": "{n}, me parece que o orçamento foi o que travou da última vez. Como está esse cenário hoje?",
    "Sem necessidade": "{n}, parece que vocês já resolveram o marketing por outro caminho. Como está o resultado disso hoje?",
}


def gravar_card(conteudo):
    """Escrita atômica: o navegador nunca lê o card pela metade (página em branco sem refresh)."""
    tmp = CARD.with_suffix(".tmp")
    tmp.write_text(conteudo, encoding="utf-8")
    _trocar(tmp, CARD)


def _trocar(origem, destino):
    """No Windows o replace falha se o navegador estiver lendo o arquivo naquele instante: tenta de novo."""
    for _ in range(20):
        try:
            origem.replace(destino)
            return
        except PermissionError:
            time.sleep(0.05)


CSS_V4 = """
:root{--red:#E30613;--red2:#B0000F;--ink:#0B0B0B;--ink2:#161616;--line:#2A2A2A;--txt:#F5F5F5;--mut:#9A9A9A}
*{box-sizing:border-box}html,body{margin:0;background:var(--ink);color:var(--txt);font:16px/1.35 'Inter',system-ui,sans-serif}
.top{background:var(--red);display:flex;align-items:center;justify-content:space-between;padding:9px 20px;gap:12px}
.top img{height:32px;display:block}
.tag{font:600 14px 'Oswald',Impact,sans-serif;letter-spacing:.06em;text-transform:uppercase;background:rgba(0,0,0,.28);padding:3px 10px;border-radius:4px;white-space:nowrap}
.st{display:flex;align-items:center;gap:10px;padding:5px 18px;background:#000;border-bottom:3px solid var(--red);
 font:600 15px 'Oswald',Impact,sans-serif;letter-spacing:.05em;text-transform:uppercase}
.dot{width:14px;height:14px;border-radius:50%;background:var(--c,#2ECC71);box-shadow:0 0 0 5px color-mix(in srgb,var(--c,#2ECC71) 25%,transparent);flex:none}
.wrap{padding:14px 20px 16px}
h1{margin:0;font:700 38px/1.02 'Oswald',Impact,sans-serif;text-transform:uppercase;letter-spacing:.01em}
.emp{color:var(--red);font:600 19px 'Oswald',Impact,sans-serif;text-transform:uppercase;letter-spacing:.04em;margin:4px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:6px;overflow:hidden}
.f{background:var(--ink2);padding:8px 12px}.f.w{grid-column:1/-1}
.k{color:var(--red);font:600 12px 'Oswald',Impact,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin-bottom:1px}
.v{word-break:break-word}
.q{margin-top:12px;background:#fff;color:var(--ink);border-left:10px solid var(--red);border-radius:4px;padding:12px 16px;font-size:19px;font-weight:500}
.q .k{margin-bottom:6px}
.nx{margin-top:6px;color:var(--mut);font-size:14px}
.obs{margin:0 0 12px;background:#FFC400;color:var(--ink);border-radius:4px;padding:10px 16px;font-size:17px;font-weight:600}
.obs .k{color:var(--ink);margin-bottom:4px}
.pausa{display:grid;place-items:center;min-height:70vh;text-align:center}
.pausa h1{font-size:64px}.pausa p{color:var(--mut)}
"""


def _pagina(corpo, status, cor):
    # faixa de status só na pausa; durante a ligação ela não aparece 
    faixa = (f'<div class=st style="--c:{cor}"><span class=dot></span>{_h.escape(status)}</div>'
             if "PAUS" in status.upper() or "PARADO" in status.upper() else '<div style="height:4px;background:#000"></div>')
    return f"""<!doctype html><html lang=pt-BR><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Card do lead · V4</title>
<link rel=preconnect href=https://fonts.googleapis.com><link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Inter:wght@400;500&display=swap" rel=stylesheet>
<style>{CSS_V4}</style></head><body>{corpo[0]}
{faixa}{corpo[1]}</body></html>"""


def _cor(status):
    s = status.upper()
    if "PAUS" in s: return "#FFC400"
    if "LIGANDO" in s: return "#FFC400"
    return "#2ECC71"


def obs_importante(linha):
    """obs_card.json = {linha: texto}. Só entra o que importa (retorno pedido, terceiro atendeu, combinado).
    Lido a cada card, então dá para editar com o discador rodando."""
    try:
        return (json.loads((PASTA / "obs_card.json").read_text(encoding="utf-8")).get(str(linha)) or "").strip()
    except Exception:
        return ""


def cases_do(seg):
    """Cases da Central de Conhecimento V4 (cases_segmento.json) que batem com o segmento do lead."""
    s = (seg or "").lower()
    try:
        c = json.loads((PASTA / "cases_segmento.json").read_text(encoding="utf-8"))
    except Exception:
        return []
    if "harmoniza" in s: return c["harmonizacao"]
    if "odonto" in s: return c["odonto"]
    if "capilar" in s: return c["capilar"]
    if "emagrec" in s or "nutro" in s: return c["emagrecimento"]
    if "oftalmo" in s or "refrativa" in s: return c["oftalmo"]
    if "plástica" in s or "plastica" in s: return c["plastica"]
    if "derma" in s or "estética" in s: return c["dermato"]
    return []


def card_outbound(row, t, tentativas, status, proximo):
    e = lambda v: _h.escape(str(v or "—").strip() or "—")
    nome = (row.get("nome") or "").strip()
    pessoa = not any(x in nome.upper() for x in ("LTDA", "PARTICIPACOES", "SOCIEDADE", " S/A", " SA"))
    n = nome.split(" ")[0].title() if pessoa else ""
    emp = row["empresa"].split(" (")[0].split(" - ")[0]
    seg = (row.get("segmento_np") or "").split("/")[0].strip().lower()
    ex = "EX-CLIENTE" in (row.get("motivo") or "").upper()
    sl = (row.get("segmento_np") or "").lower()
    dor = ("muita gente pedindo preço de botox e harmonização e pouca avaliação fechada" if "harmoniza" in sl else
           "muita gente pedindo preço de implante e lente e pouca avaliação agendada" if "odonto" in sl else
           "muita gente pedindo preço do transplante e pouca avaliação marcada" if "capilar" in sl else
           "muita gente perguntando preço da cirurgia de miopia e pouca consulta marcada" if ("refrativa" in sl or "oftalmo" in sl) else
           "muito orçamento de cirurgia enviado e paciente que some depois" if "plástica" in sl else
           "muita curioso perguntando de tratamento e pouca consulta fechada" if ("emagrec" in sl or "nutro" in sl) else
           "muita gente pedindo preço de procedimento e pouca avaliação agendada")
    art = "o" if re.match(r"(instituto|hospital|centro|consultório|grupo|studio|espaço)", emp, re.I) else "a"
    trat = n or "Doutor(a)"  # só o primeiro nome: nem todo dono é médico
    gg = "" if (row.get("google") or "").upper().startswith("SIM") else " E reparei que no Google vocês quase não aparecem."
    if ex:
        perg = (f"{trat}, {art} {emp} já caminhou com a V4 um tempo atrás, e vi que vocês seguem com {row.get('anuncios_meta')} anúncios no ar. "
                "O que faltou naquela época para dar certo do jeito que você esperava?")
    else:
        perg = (f"{trat}, vi que {art} {emp} está com {row.get('anuncios_meta')} anúncios rodando no Meta.{gg} "
                "Seria um absurdo eu te tomar 30 segundos para explicar por que liguei? "
                f"O que mais vejo em clínica nesse volume é {dor}. Como está isso aí hoje?")
    proc = ("botox e harmonização" if "harmoniza" in sl else "implante e protocolo" if "odonto" in sl else "transplante" if "capilar" in sl else
            "cirurgia refrativa" if ("refrativa" in sl or "oftalmo" in sl) else "cirurgia" if "plástica" in sl else
            "protocolo de emagrecimento" if ("emagrec" in sl or "nutro" in sl) else "procedimento")
    quali = ["De cada 10 pessoas que chamam no WhatsApp pelo anúncio, quantas sentam na cadeira para a avaliação?",
             "Quando o paciente pergunta preço no WhatsApp, a recepção passa o valor ou puxa para a avaliação?",
             f"Você sabe quanto custa cada paciente que FECHA {proc}, e não cada lead?"]
    quali.append({"botox e harmonização": "O botox vira porta de entrada para tratamento maior, ou o paciente faz e só volta no retoque?",
                  "implante e protocolo": "Quantos implantes ou protocolos você fecha por mês hoje, e quantos a estrutura aguentaria?",
                  "transplante": "Quantas cirurgias por mês a equipe faz hoje, e quantas aguentaria fazer?",
                  "cirurgia refrativa": "Quanto do faturamento vem de cirurgia particular e quanto de consulta de convênio?",
                  "cirurgia": "De cada 10 orçamentos de cirurgia enviados, quantos fecham? Quem faz o follow-up?",
                  "protocolo de emagrecimento": "Quantos meses o paciente fica no protocolo, e quantos renovam?"}.get(proc,
                  "Qual procedimento você mais quer vender hoje, e qual está com a agenda mais vazia?"))
    if ex: quali.insert(0, "Por que saiu da V4 e o que mudaria para voltar?")
    if not pessoa:
        perg = f"Pedir o nome do(a) dono(a): o decisor cadastrado é uma empresa ({nome}). " + perg
    tels = "".join((f"<b style='color:#FFC400'>▶ {_h.escape(x)}</b>" if row['telefone'][-8:] in "".join(c for c in x if c.isdigit()) else _h.escape(x)) + "<br>"
                   for x in (row.get("todos_tel") or "").split(" | "))
    campos = [("Decisor", f"{nome} · {row.get('cargo','')}"), ("Segmento", row.get("segmento_np")), ("CNPJ", row.get("cnpj")),
              ("Anúncios Meta", row.get("anuncios_meta")), ("Google Ads", row.get("google")), ("Faturamento", row.get("faturamento")),
              ("E-mail decisor", row.get("email_decisor")), ("E-mail corporativo", row.get("email_corp"))]
    if row.get("abertura"):  # pergunta de abertura escrita para este lead (coluna opcional "abertura" na fila)
        perg = row["abertura"]
    grid = "".join(f"<div class=f><div class=k>{k}</div><div class=v>{e(v)}</div></div>" for k, v in campos)
    grid = f"<div class=f><div class=k>Telefones (ligando o ▶)</div><div class=v>{tels}</div></div>" + grid
    grid += f"<div class='f w'><div class=k>Motivo da escolha</div><div class=v>{e(row.get('motivo'))}</div></div>"
    grid += f"<div class='f w'><div class=k>Biblioteca de anúncios</div><div class=v><a style='color:#9AD' target=_blank href='{_h.escape(row.get('link',''))}'>abrir anúncios ativos</a></div></div>"
    base0 = row["linha"].split(".")[0]
    try:
        enr = json.loads((PASTA / "enriquecimento.json").read_text(encoding="utf-8")).get(base0, {})
    except Exception:
        enr = {}
    qq = urllib.parse.quote(row["empresa"].replace("(", "").replace(")", ""))
    lk = lambda u, t: f"<a style='color:#9AD' target=_blank href='{_h.escape(u)}'>{_h.escape(t)}</a>"
    links = [lk(f"https://www.google.com/search?q={qq}", "Google (avaliações e perfil)")]
    links.append(lk(f"https://www.instagram.com/{enr['instagram']}/", "@" + enr["instagram"]) if enr.get("instagram")
                 else lk(f"https://www.google.com/search?q=site:instagram.com+{qq}", "Instagram não achado (buscar)"))
    if enr.get("site"): links.append(lk(enr["site"], "Site"))
    grid += f"<div class='f w'><div class=k>Links</div><div class=v>{' · '.join(links)}</div></div>"
    vul = "".join(f"<br>• {_h.escape(x)}" for x in enr.get("vulns", []))
    cs = cases_do(row.get("segmento_np"))
    nomes = []
    for nm, _u in cs:
        nm = re.split(r" \(| —", nm)[0].strip()
        if nm not in nomes: nomes.append(nm)
    if nomes:
        frase = "Já atendemos clínicas como " + (", ".join(nomes[:2]) + " e " + nomes[2] if len(nomes) >= 3 else " e ".join(nomes)) + "."
        grid += f"<div class='f w'><div class=k>Cases (falar rápido)</div><div class=v style='font-size:18px;font-weight:600'>{_h.escape(frase)}</div></div>"
    base = row["linha"].split(".")[0]
    topo = f"""<div class=top><img src="v4_logo.png" alt="V4 Company"><span class=tag>Outbound · Linha {base} · Nº {row.get('tel_n')} ({e(row.get('tel_tipo'))}) · Tent. {t}/{tentativas}</span></div>"""
    obs = obs_importante(base)
    alerta = "<div class=obs><div class=k>⚠ Ex-cliente V4</div>Abordagem de reativação: entender por que saiu antes de vender.</div>" if ex else ""
    caixa = f"<div class=obs><div class=k>⚠ Observação importante</div>{_h.escape(obs)}</div>" if obs else ""
    corpo = f"""<div class=wrap><h1>{e(nome)}</h1><div class=emp>{e(row.get('empresa'))}</div>
{alerta}{caixa}{f"<div class=obs style='background:#E30613;color:#fff'><div class=k style='color:#fff'>🎯 Vulnerabilidades</div><span style='font-size:16px;font-weight:500'>{vul[4:]}</span></div>" if vul else ""}<div class=grid>{grid}</div>
<div class=q><div class=k>Abertura · Chris Voss</div>{_h.escape(perg)}</div>
<div class=f style="margin-top:10px;border-radius:4px"><div class=k>Perguntas de qualificação</div><div class=v>{"<br>".join("• " + _h.escape(x) for x in quali)}</div></div>
<div class=nx>{_h.escape(proximo)}</div></div>"""
    gravar_card(_pagina((topo, corpo), status, _cor(status)))


def escrever_card(row, t, tentativas, status="", proximo=""):
    if row.get("anuncios_meta") is not None:
        return card_outbound(row, t, tentativas, status, proximo)
    n = (row.get("nome") or "").strip().split(" ")[0].title()
    mot = (row.get("motivo_perda") or "").strip()
    perg = PERGUNTAS.get(mot, "{n}, você conversou com a V4 um tempo atrás. O que te fez buscar a gente naquela época?").format(n=n)
    e = lambda v: _h.escape(str(v or "—").strip() or "—")
    campos = [("Telefone", normalizar(row.get("telefone", ""))), ("Cargo", row.get("cargo")), ("Segmento", row.get("segmento")), ("CNPJ", row.get("cnpj")),
              ("E-mail", row.get("email")), ("Origem", f"{row.get('origem','')} / {row.get('canal','')}"),
              ("Temperatura", f"{row.get('temperatura','')} · perdido há {row.get('dias_desde_perda','')} meses"),
              ("SDR antigo", f"{row.get('sdr','')}{(' / closer ' + row['closer']) if row.get('closer') else ''}"),
              ("Motivo da perda", mot)]
    if row.get("trilha"):  # planilha "reunião sem venda": outras colunas e outra abertura
        campos = [("Telefone", normalizar(row.get("telefone", ""))), ("Trilha", row.get("trilha")), ("Fase", row.get("fase")),
                  ("Data da reunião", row.get("data_reuniao")), ("Faturamento", row.get("faturamento")), ("Origem", row.get("canal"))]
        if row["trilha"].startswith("A"):
            perg = f"{n}, parece que a proposta da V4 ficou parada no meio do caminho. O que travou do seu lado?"
        else:
            perg = (f"{n}, a gente conversou na reunião de {row.get('data_reuniao','')} e parece que naquele momento não fez sentido fechar. "
                    "O que mudou por aí desde então?")
    grid = "".join(f"<div class=f><div class=k>{k}</div><div class=v>{e(v)}</div></div>" for k, v in campos)
    if not row.get("trilha"):
        grid += f"<div class='f w'><div class=k>Notas da perda</div><div class=v>{e(row.get('notas_perda'))}</div></div>"
    topo = f"""<div class=top><img src="v4_logo.png" alt="V4 Company"><span class=tag>Linha {row['linha']} · Tentativa {t}/{tentativas}</span></div>"""
    obs = obs_importante(row["linha"])
    caixa = f"<div class=obs><div class=k>⚠ Observação importante</div>{_h.escape(obs)}</div>" if obs else ""
    corpo = f"""<div class=wrap><h1>{e(row.get('nome'))}</h1><div class=emp>{e(row.get('empresa'))}</div>
{caixa}<div class=grid>{grid}</div>
<div class=q><div class=k>Abertura · Chris Voss</div>{_h.escape(perg)}</div>
<div class=nx>{_h.escape(proximo)}</div></div>"""
    gravar_card(_pagina((topo, corpo), status, _cor(status)))


def escrever_shell():
    """card.html: página fixa que busca card_atual.html e só troca o conteúdo quando muda (sem piscar)."""
    modelo = Path(__file__).resolve().parent / "card.html"  # layout de 2 colunas (sistema/card.html)
    if modelo.exists():
        (PASTA / "card.html").write_text(modelo.read_text(encoding="utf-8"), encoding="utf-8")
        return
    (PASTA / "card.html").write_text(f"""<!doctype html><html lang=pt-BR><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Card do lead · V4</title>
<link rel=preconnect href=https://fonts.googleapis.com><link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Inter:wght@400;500&display=swap" rel=stylesheet>
<style>{CSS_V4}
#off{{position:fixed;right:12px;bottom:10px;font:12px system-ui;color:#777;display:none}}</style></head>
<body><div id=app></div><div id=off>sem conexão com o discador…</div>
<script>
let ultimo = "";
async function tick() {{
  try {{
    const r = await fetch("card_atual.html?t=" + Date.now(), {{cache: "no-store"}});
    const txt = await r.text();
    document.getElementById("off").style.display = "none";
    if (txt && txt !== ultimo && txt.includes("</body>")) {{
      ultimo = txt;
      const doc = new DOMParser().parseFromString(txt, "text/html");
      document.getElementById("app").innerHTML = doc.body.innerHTML;
      document.title = (doc.querySelector("h1")?.textContent || "Card do lead") + " · V4";
    }}
  }} catch (e) {{ document.getElementById("off").style.display = "block"; }}
}}
tick(); setInterval(tick, 700);
</script></body></html>""", encoding="utf-8")


def card_pausa():
    topo = """<div class=top><img src="v4_logo.png" alt="V4 Company"><span class=tag>Discador</span></div>"""
    corpo = """<div class="wrap pausa"><div><h1>Pausa</h1><p>Nenhuma ligação nova até você liberar.</p></div></div>"""
    gravar_card(_pagina((topo, corpo), "Discador parado", "#FFC400"))


def token():
    for l in ENV.read_text(encoding="utf-8").splitlines():
        if l.strip().startswith("API4COM_TOKEN="):
            return l.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("API4COM_TOKEN não encontrado")


TOKEN = token()


def req(method, path, body=None, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
                               headers={"Authorization": TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"erro": str(e)}


def normalizar(tel):
    d = "".join(c for c in str(tel) if c.isdigit())
    if d.startswith("55") and len(d) in (12, 13):
        return "+" + d
    if len(d) in (10, 11):
        return "+55" + d
    return "+" + d if d else ""


def cdr(call_id, numero, inicio):
    """Registro da ligação: mesmo id, ou mesmo número iniciado depois de `inicio` (horário local)."""
    f = json.dumps({"where": {"from": RAMAL}, "order": "started_at DESC", "limit": 10})
    st, js = req("GET", "/calls?page=1&filter=" + urllib.parse.quote(f), timeout=30)
    dados = (js.get("data") or []) if isinstance(js, dict) else []
    lim = (inicio - timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%S")
    for c in dados:
        if c.get("id") == call_id:
            return c
    for c in dados:
        if numero[-8:] in str(c.get("to", "")) and str(c.get("started_at", ""))[:19] >= lim:
            return c
    return None


def ligar(numero, meta):
    inicio = datetime.now()
    st, js = req("POST", "/calls", {"extension": RAMAL, "caller": RAMAL, "called": numero, "metadata": meta}, timeout=180)
    call_id = js.get("id", "") if isinstance(js, dict) else ""
    print(f"  POST {numero} enviado {inicio:%H:%M:%S} respondeu {datetime.now():%H:%M:%S} http={st}", flush=True)
    reg = None
    if st != 200:  # falhou / não atendeu: não há o que esperar
        time.sleep(2)
        return st, js, call_id, cdr(call_id, numero, inicio)
    # espera a ligação terminar (sem limite curto: lead atendido pode falar muito)
    for i in range(1800):  # até ~60 min
        time.sleep(2)
        reg = cdr(call_id, numero, inicio)
        if reg and reg.get("ended_at"):
            break
        if reg is None and i >= 45:  # 90 s sem registro: segue
            break
    return st, js, call_id, reg


def listar_cdr():
    f = json.dumps({"where": {"from": RAMAL}, "order": "started_at DESC", "limit": 40})
    st, js = req("GET", "/calls?page=1&filter=" + urllib.parse.quote(f), timeout=30)
    return (js.get("data") or []) if isinstance(js, dict) else []


def main():
    from collections import deque
    escrever_shell()
    fila = sys.argv[1]
    tentativas = int(sys.argv[sys.argv.index("--tentativas") + 1]) if "--tentativas" in sys.argv else 3
    a_partir = int(sys.argv[sys.argv.index("--a-partir") + 1]) if "--a-partir" in sys.argv else 0
    SONDA = 4  # s entre tentativas de disparo enquanto o ramal está ocupado (limite API: 15/min)
    leads = [r for r in csv.DictReader(open(fila, encoding="utf-8")) if float(r["linha"]) >= a_partir]
    novos = deque(leads)
    prontos = deque()          # (row, proxima_tentativa)
    pendentes = []             # dict(row, t, numero, inicio)
    usados = set()
    novo = not RESULTADOS.exists()
    out = open(RESULTADOS, "a", newline="", encoding="utf-8")
    w = csv.writer(out)
    if novo:
        w.writerow(["linha", "nome", "telefone", "tentativa", "call_id", "http", "duracao", "hangup_cause", "hora", "resposta"])
        out.flush()
    ocupado_desde = None
    ultimo_cdr = 0
    atendeu_base = set()

    seq_morto = {}

    def resolver(forcar=False):
        nonlocal ultimo_cdr
        if not pendentes or (not forcar and time.time() - ultimo_cdr < 8):
            return
        ultimo_cdr = time.time()
        dados = listar_cdr()
        for p in list(pendentes):
            lim = (p["inicio"] - timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%S")
            reg = next((c for c in reversed(dados) if c.get("id") not in usados and p["numero"][-8:] in str(c.get("to", ""))
                        and str(c.get("started_at", ""))[:19] >= lim and c.get("ended_at")), None)
            idade = (datetime.now() - p["inicio"]).total_seconds()
            if not reg and idade < 600:
                continue
            pendentes.remove(p)
            row, t = p["row"], p["t"]
            dur = (reg or {}).get("duration", "")
            cause = (reg or {}).get("hangup_cause", "SEM_REGISTRO")
            if reg: usados.add(reg["id"])
            w.writerow([row["linha"], row["nome"], p["numero"], t, (reg or {}).get("id", ""), 200, dur, cause,
                        datetime.now().isoformat(timespec="seconds"), ""]); out.flush()
            atendeu = isinstance(dur, (int, float)) and dur >= LIMITE_ATENDIDA
            if atendeu: atendeu_base.add(row["linha"].split(".")[0])
            print(f"L{row['linha']} {row['nome']} t{t}: dur={dur} cause={cause}" + (f" ATENDEU? ({dur}s)" if atendeu else ""), flush=True)
            morto = cause in ("NUMBER_CHANGED", "UNALLOCATED_NUMBER") and not dur
            seq_morto[row["linha"]] = seq_morto.get(row["linha"], 0) + 1 if morto else 0
            if not atendeu and seq_morto.get(row["linha"], 0) >= 2:  # 2 mortas seguidas: número morto, não gasta a 3ª
                print(f"NUMERO_MORTO L{row['linha']} {row['nome']}: 2 tentativas sem linha — desiste deste número", flush=True)
            elif not atendeu and t < tentativas:
                prontos.append((row, t + 1))
            elif not atendeu:
                print(f"FIM_SEM_CONTATO L{row['linha']} {row['nome']}", flush=True)

    alvo = None
    ativo = None
    ultimo_card = None
    todos = [r for r in csv.DictReader(open(fila, encoding="utf-8"))]  # antes do bloco abaixo (bug: card errado após reinício)
    try:  # após reinício: a última ligação disparada pode estar em andamento
        for l in reversed(open(PASTA / "discador_log.txt", encoding="utf-8").read().splitlines()):
            if "DISCOU L" in l:
                ln = l.split("DISCOU L")[1].split()[0]; tt = int(l.split(" t")[-1].split()[0])
                hh = datetime.strptime(datetime.now().strftime("%Y-%m-%d ") + l.split()[-1], "%Y-%m-%d %H:%M:%S")
                ultimo_card = (next(r for r in todos if r["linha"] == ln), tt, hh)
                break
    except Exception:
        pass
    if ultimo_card and (datetime.now() - ultimo_card[2]).total_seconds() < 600:
        ativo = ultimo_card  # mostra a ligação em andamento, não o próximo
    # retomar: tentativas já feitas em resultados.csv
    feitas, atendeu_ = {}, set()
    if RESULTADOS.exists():
        for r in csv.DictReader(open(RESULTADOS, encoding="utf-8")):
            try: tt = int(r["tentativa"])
            except: continue
            feitas[r["linha"]] = max(feitas.get(r["linha"], 0), tt)
            if r["hangup_cause"] == "NUMERO_INVALIDO": feitas[r["linha"]] = 99
            try:
                if float(r["duracao"]) >= LIMITE_ATENDIDA: atendeu_.add(r["linha"])
            except: pass
    todos = [r for r in csv.DictReader(open(fila, encoding="utf-8"))]
    atendeu_base.update(x.split(".")[0] for x in atendeu_)
    por_l = {r["linha"]: r for r in todos}
    resolvidas = set()
    if RESULTADOS.exists():
        for r in csv.DictReader(open(RESULTADOS, encoding="utf-8")):
            resolvidas.add((r["linha"], r["tentativa"]))
    # ligações disparadas (log) que ainda não têm resultado -> pendentes, contam como feitas
    try:
        hoje = datetime.now().strftime("%Y-%m-%d ")
        for l in open(PASTA / "discador_log.txt", encoding="utf-8").read().splitlines():
            if "DISCOU L" not in l:
                continue
            ln = l.split("DISCOU L")[1].split()[0]; tt = int(l.split(" t")[-1].split()[0])
            feitas[ln] = max(feitas.get(ln, 0), tt)
            if (ln, str(tt)) not in resolvidas and ln in por_l and ln not in atendeu_:
                ini = datetime.strptime(hoje + l.split()[-1], "%Y-%m-%d %H:%M:%S")
                if (datetime.now() - ini).total_seconds() < 3600:
                    pendentes.append({"row": por_l[ln], "t": tt, "numero": normalizar(por_l[ln]["telefone"]), "inicio": ini})
                    resolvidas.add((ln, str(tt)))
    except Exception as e:
        print("aviso log:", e, flush=True)
    pend_l = {p["row"]["linha"] for p in pendentes}
    novos.clear()
    for r in todos:
        n = feitas.get(r["linha"], 0)
        if r["linha"] in atendeu_ or n >= tentativas or r["linha"] in pend_l: continue
        if n > 0: prontos.append((r, n + 1))
        elif float(r["linha"]) >= a_partir: novos.append(r)
    print(f"Retomando: {len(prontos)} retentativas + {len(novos)} novos", flush=True)
    por_linha = {r["linha"]: r for r in todos}
    RET = PASTA / "retornos.csv"   # linha,hora(HH:MM ou vazio=agora),feito

    def checar_retornos():
        if not RET.exists():
            return
        linhas = list(csv.DictReader(open(RET, encoding="utf-8")))
        mudou = False
        agora = datetime.now().strftime("%H:%M")
        for r in linhas:
            if r.get("feito") or (r.get("hora") and r["hora"] > agora):
                continue
            row = por_linha.get(r["linha"])
            if row:
                prontos.appendleft((dict(row, _retorno=True), feitas.get(r["linha"], 0) + 1))
                print(f"RETORNO agendado entrou na fila: L{r['linha']} {row['nome']} ({r.get('hora') or 'agora'})", flush=True)
            r["feito"] = "sim"; mudou = True
        if mudou:
            with open(RET, "w", newline="", encoding="utf-8") as fh:
                ww = csv.DictWriter(fh, fieldnames=["linha", "hora", "feito"]); ww.writeheader(); ww.writerows(linhas)

    # LIMITE DURO: no máximo `tentativas` ligações por número por dia (conta no registro da API + disparos desta sessão)
    from collections import Counter
    hoje_iso = datetime.now().strftime("%Y-%m-%d")
    discadas = Counter()
    for pg in range(1, 30):
        f = json.dumps({"where": {"from": RAMAL}, "order": "started_at DESC"})
        st_, js_ = req("GET", f"/calls?page={pg}&filter=" + urllib.parse.quote(f), timeout=30)
        dados_ = (js_.get("data") or []) if isinstance(js_, dict) else []
        if not dados_: break
        for c in dados_:
            if str(c.get("started_at", ""))[:10] == hoje_iso:
                discadas[str(c.get("to", ""))[-8:]] += 1
        if str(dados_[-1].get("started_at", ""))[:10] < hoje_iso: break
    for p_ in pendentes:  # disparadas e ainda sem registro
        discadas[p_["numero"][-8:]] += 1
    print(f"Limite: {sum(discadas.values())} ligações hoje já contadas", flush=True)

    PAUSA = PASTA / "PAUSA"
    ultima = None  # última chamada disparada: se o lead já desligou e o ramal segue preso, libera a linha morta

    def liberar_linha_morta():
        """O lead já desligou (registro da API tem ended_at) mas o webphone ficou preso na linha.
        Derruba só essa perna morta — não há ninguém do outro lado, então não é derrubar conversa."""
        if not ultima or ultima["liberada"] or not ultima["id"] or time.time() - ultima["check"] < 4:
            return
        ultima["check"] = time.time()
        lim = (ultima["inicio"] - timedelta(seconds=10)).strftime("%Y-%m-%dT%H:%M:%S")
        reg = next((c for c in listar_cdr() if ultima["numero"][-8:] in str(c.get("to", ""))
                    and str(c.get("started_at", ""))[:19] >= lim), None)
        if not reg or not reg.get("ended_at"):
            return  # ainda em ligação de verdade: não mexe
        try:
            fim = datetime.strptime(str(reg["ended_at"])[:19], "%Y-%m-%dT%H:%M:%S")  # API grava hora local com "Z"
            desde = (datetime.now() - fim).total_seconds()
        except Exception:
            desde = 99
        if desde < 3:
            return
        stl, jsl = req("POST", f"/calls/{ultima['id']}/hangup", timeout=15)
        ultima["liberada"] = True
        print(f"  LIBEROU {RAMAL} (lead desligou há {int(desde)}s, linha morta) http={stl}", flush=True)

    adiados = 0
    while True:
        if PAUSA.exists():
            resolver()
            if ativo:
                escrever_card(ativo[0], ativo[1], tentativas, "PAUSADO — nenhuma ligação nova até você liberar",
                              "Última ligação disparada: este lead")
            else:
                card_pausa()
            time.sleep(2); continue
        checar_retornos()
        resolver()
        if alvo is None:
            if prontos:
                alvo = prontos.popleft()
            elif novos:
                alvo = (novos.popleft(), 1)
            elif pendentes:
                time.sleep(SONDA); resolver(True); continue
            else:
                break
        row, t = alvo
        numero = normalizar(row["telefone"])
        if len(numero) < 12:
            w.writerow([row["linha"], row["nome"], row["telefone"], t, "", 422, "", "NUMERO_INVALIDO", datetime.now().isoformat(timespec="seconds"), ""]); out.flush()
            print(f"NUMERO_INVALIDO L{row['linha']} {row['nome']} ({row['telefone'][:20]})", flush=True)
            alvo = None; continue
        try:
            bloqueados = set(open(PASTA / "nao_ligar.txt", encoding="utf-8").read().split())
        except FileNotFoundError:
            bloqueados = set()
        base_l = row["linha"].split(".")[0]
        try:
            errados = set(open(PASTA / "numero_errado.txt", encoding="utf-8").read().split())
        except FileNotFoundError:
            errados = set()
        if row["linha"] in errados:
            print(f"NUMERO_ERRADO L{row['linha']} {row['nome']}: pulando este número", flush=True)
            alvo = None; continue
        if row["linha"] in bloqueados or base_l in {b.split(".")[0] for b in bloqueados}:  # bloqueio por lead vem do transcritor (HUMANO), não da duração: caixa postal longa não bloqueia
            print(f"BLOQUEADO L{row['linha']} {row['nome']}: já conversou com o SDR — não religar", flush=True)
            alvo = None; continue
        # CASCATA: só passa para o próximo número do lead quando os anteriores esgotaram sem atender
        # ou eram pessoa errada. Número que já deu certo fica sozinho (os outros vão para numero_errado.txt).
        def vivo(r_):
            if r_["linha"] in errados or r_["linha"] in bloqueados:
                return False
            return discadas[normalizar(r_["telefone"])[-8:]] < tentativas
        partes_ = row["linha"].split(".")
        if len(partes_) == 2 and partes_[1].isdigit():
            lead_, n_ = base_l, int(partes_[1])
            anteriores = [r_ for r_ in list(novos) + [x[0] for x in prontos] + [p["row"] for p in pendentes]
                          if r_["linha"].split(".")[0] == lead_ and len(r_["linha"].split(".")) == 2
                          and r_["linha"].split(".")[1].isdigit() and int(r_["linha"].split(".")[1]) < n_ and vivo(r_)]
            if anteriores and not row.get("_retorno"):
                if t == 1 and feitas.get(row["linha"], 0) == 0:
                    novos.append(row)
                else:
                    prontos.append((row, t))
                adiados += 1
                if adiados > len(novos) + len(prontos):
                    adiados = 0; time.sleep(SONDA); resolver(True)
                alvo = None; continue
        adiados = 0
        if discadas[numero[-8:]] >= tentativas:
            print(f"LIMITE L{row['linha']} {row['nome']}: já tem {discadas[numero[-8:]]} ligações hoje — pulando", flush=True)
            alvo = None; continue
        t = discadas[numero[-8:]] + 1  # tentativa real (pelo registro), não a estimada
        if (ativo is None or ativo[0] is row) and ocupado_desde is None:
            escrever_card(row, t, tentativas, f"LIGANDO — atenda o {RAMAL}")
        inicio = datetime.now()
        _t0 = time.time()
        st, js = req("POST", "/calls", {"extension": RAMAL, "caller": RAMAL, "called": numero, "metadata": {"linha": row["linha"], "tentativa": t}}, timeout=60)
        try:
            with open(PASTA / "sonda_log.txt", "a", encoding="utf-8") as _fh:
                _fh.write(f"{inicio:%H:%M:%S} L{row['linha']} http={st} post={time.time()-_t0:.1f}s {str(js)[:90]}\n")
        except Exception:
            pass
        if st == 200:
            discadas[numero[-8:]] += 1
            print(f"  DISCOU L{row['linha']} {row['nome']} t{t} {inicio:%H:%M:%S}", flush=True)
            try:  # para o ouvinte.py saber qual ligação desligar se cair na caixa postal
                tmp = PASTA / "chamada_atual.tmp"
                tmp.write_text(json.dumps({"id": (js or {}).get("id", ""), "linha": row["linha"], "nome": row["nome"],
                                           "inicio": inicio.timestamp()}), encoding="utf-8")
                _trocar(tmp, PASTA / "chamada_atual.json")
            except Exception:
                pass
            pendentes.append({"row": row, "t": t, "numero": numero, "inicio": inicio})
            ultima = {"id": (js or {}).get("id", ""), "numero": numero, "inicio": inicio, "liberada": False, "check": 0}
            escrever_card(row, t, tentativas, f"EM LIGAÇÃO desde {inicio:%H:%M:%S}")
            ativo = (row, t, inicio)
            alvo = None; ocupado_desde = None
            # TRAVA: a API aceita um 2º POST enquanto o ramal ainda está tocando (não conta como ocupado) e o card
            # trocava de lead com outra pessoa na linha. Só dispara a próxima quando esta tiver resultado ou após 25 s.
            _pend = pendentes[-1]
            _t0b = time.time()
            while time.time() - _t0b < 45 and _pend in pendentes:  # 45 s cobre o toque do lead (com 25 s saíam 2 ligações; esperar o fim deixava 60 s ociosos)
                time.sleep(2); resolver(True)
            continue
        if st == 422:
            w.writerow([row["linha"], row["nome"], numero, t, "", 422, "", "NUMERO_INVALIDO", datetime.now().isoformat(timespec="seconds"), ""]); out.flush()
            print(f"NUMERO_INVALIDO L{row['linha']} {row['nome']}", flush=True)
            alvo = None; continue
        if st in (0, 404):
            print(f"PARANDO: http={st} {js}", flush=True); return 2
        # 424/429/5xx: ramal ocupado (ou webphone fora) -> tenta de novo em SONDA s
        if st == 424:
            liberar_linha_morta()
        if ocupado_desde is None:
            print(f"  OCUPADO http={st} {datetime.now():%H:%M:%S} {str(js)[:120]}", flush=True)
        ocupado_desde = ocupado_desde or time.time()
        espera = time.time() - ocupado_desde
        if int(espera) % 30 < SONDA and espera > 5:
            print(f"  ainda ocupado {int(espera)}s http={st}", flush=True)
        if not ativo and ultimo_card:
            ativo = ultimo_card
        if ativo:
            escrever_card(ativo[0], ativo[1], tentativas, f"EM LIGAÇÃO desde {ativo[2]:%H:%M:%S}",
                          f"Próximo da fila: {row['nome']} (linha {row['linha']}) — sai assim que esta ligação cair")
        if espera > 900 and int(espera) % 300 < SONDA:
            print(f"ALERTA: {RAMAL} recusando há {int(espera)}s (webphone offline?) http={st}", flush=True)
        time.sleep(SONDA if st != 429 else 8)
    resolver(True)
    print("FILA CONCLUÍDA", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
