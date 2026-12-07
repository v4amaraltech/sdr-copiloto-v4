#!/usr/bin/env python3
"""Enriquece AI (Supabase) pelo login do Chrome de automação. NUNCA abre aba nem rouba a tela.

Uso (com PASTA_LISTA apontando para a lista, que tem o enriquece_ids.json {linha: lead_id}):
  python enriquece.py obs <linha> "<texto>"                  # acrescenta em "Observação Decisor"
  python enriquece.py timing <linha> "<texto>"               # campo T (Timing)
  python enriquece.py retorno <linha> <AAAA-MM-DDTHH:MM> ["nota"]  # "Retorno agendado" (aparece no Cockpit)
  python enriquece.py nota_ligacao <linha> "<texto>"         # nota na última ligação atendida do lead
  python enriquece.py vincular [AAAA-MM-DD]                  # liga as chamadas do ramal sem lead ao lead certo
  python enriquece.py ver <linha>
  python enriquece.py eu                                     # mostra seu user_id e org_id (tirados do login)

Se o login vencer e não houver aba do Enriquece aberta, o comando sai com SEM_TOKEN e a anotação fica
guardada em dados\\enriquece_pendente.txt para o Claude reenviar depois.
"""
import base64, json, re, sys, time, urllib.request, urllib.parse
from datetime import datetime, timedelta

import chrome_cdp as C
from config import RAIZ, env, pasta_lista

BASE = env("ENRIQUECE_URL", "https://dhkmonctyoaenejemkrt.supabase.co") + "/rest/v1/"
ANON = env("ENRIQUECE_ANON")
RAMAL = env("RAMAL")
CF_OBS = env("ENRIQUECE_CF_OBS", "5d7289de-bea5-4eb9-9423-b17172ffd7cb")       # Observação Decisor
CF_TIMING = env("ENRIQUECE_CF_TIMING", "b977200d-d256-48ad-a6a8-737072b1080d")  # T (Timing)
DADOS = RAIZ / "dados"; DADOS.mkdir(exist_ok=True)
CACHE = DADOS / ".enriquece_token"
PEND = DADOS / "enriquece_pendente.txt"

JS_TOKEN = r'''(function(){const c=Object.fromEntries(document.cookie.split("; ").map(x=>[x.split("=")[0],decodeURIComponent(x.split("=").slice(1).join("="))]));const k=Object.keys(c).find(x=>x.endsWith("-auth-token.0"))||"";let v=(c[k]||"")+(c[k.replace(/0$/,"1")]||"");if(v.startsWith("base64-"))v=atob(v.slice(7).replace(/-/g,"+").replace(/_/g,"/"));return JSON.parse(v).access_token})()'''


def _jwt(tk):
    p = tk.split(".")[1]; p += "=" * (-len(p) % 4)
    return json.loads(base64.urlsafe_b64decode(p))


def token():
    if CACHE.exists():
        tk = CACHE.read_text().strip()
        try:
            if _jwt(tk)["exp"] - time.time() > 120:
                return tk
        except Exception:
            pass
    try:
        aba = C.achar("enriqueceai.com.br")
        tk = C.avaliar(aba, JS_TOKEN) if aba else None
    except Exception:
        tk = None
    if not tk:
        with open(PEND, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"quando": datetime.now().isoformat(timespec="seconds"), "args": sys.argv[1:]}, ensure_ascii=False) + "\n")
        sys.exit("SEM_TOKEN: não há aba do Enriquece logada no Chrome de automação (não abro sozinho). Anotação guardada em dados\\enriquece_pendente.txt.")
    CACHE.write_text(tk)
    return tk


TOK = None


def api(metodo, caminho, corpo=None):
    global TOK
    TOK = TOK or token()
    h = {"apikey": ANON, "Authorization": "Bearer " + TOK, "Content-Type": "application/json", "Prefer": "return=representation"}
    req = urllib.request.Request(BASE + caminho, method=metodo, headers=h,
                                 data=json.dumps(corpo).encode() if corpo is not None else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read().decode()
        return json.loads(t) if t else None


def eu():
    j = _jwt(TOK or token())
    return j["sub"], (j.get("user_metadata") or {}).get("invited_to_org") or env("ENRIQUECE_ORG_ID")


def ids():
    p = pasta_lista()
    f = p / "enriquece_ids.json" if p else None
    return json.loads(f.read_text(encoding="utf-8")) if f and f.exists() else {}


def lead_id(linha):
    lid = ids().get(str(linha).split(".")[0])
    if not lid:
        sys.exit(f"Linha {linha} não está no enriquece_ids.json desta lista (lead não cadastrado no Enriquece).")
    return lid


def lead(lid):
    return api("GET", f"leads?select=id,nome_fantasia,first_name,phones,custom_field_values,instagram,website,status&id=eq.{lid}")[0]


def set_cf(lid, chave, valor):
    cf = dict(lead(lid)["custom_field_values"] or {})
    cf[chave] = valor
    api("PATCH", f"leads?id=eq.{lid}", {"custom_field_values": cf})


def dig(s):
    return re.sub(r"\D", "", str(s or ""))


def vincular(dia=None):
    dia = dia or datetime.now().strftime("%Y-%m-%d")
    fim = (datetime.strptime(dia, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    calls = api("GET", f"calls?select=id,destination,started_at,duration_seconds&origin=eq.{RAMAL}&lead_id=is.null"
                       f"&started_at=gte.{dia}T00:00:00&started_at=lt.{fim}T06:00:00")
    lids = list(set(ids().values()))
    if not lids:
        print("Nenhum lead mapeado em enriquece_ids.json."); return
    leads = api("GET", "leads?select=id,nome_fantasia,telefone,phones&id=in.(" + ",".join(lids) + ")")
    tel = {}
    for l in leads:
        for n in [l.get("telefone")] + [p.get("numero") for p in (l.get("phones") or []) if isinstance(p, dict)]:
            if len(dig(n)) >= 8:
                tel[dig(n)[-8:]] = l
    feitos = 0
    for c in calls:
        l = tel.get(dig(c["destination"])[-8:])
        if l:
            api("PATCH", f"calls?id=eq.{c['id']}", {"lead_id": l["id"]})
            feitos += 1
            print(f"VINCULOU {c['started_at'][11:16]} {c['destination']} {c['duration_seconds']}s -> {l['nome_fantasia']}")
    print(f"{feitos} de {len(calls)} ligações sem lead foram vinculadas ({dia}).")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "eu":
        u, o = eu(); print("ENRIQUECE_USER_ID =", u); print("ENRIQUECE_ORG_ID  =", o)
    elif cmd == "vincular":
        vincular(a[1] if len(a) > 1 else None)
    elif cmd == "obs":
        lid = lead_id(a[1])
        atual = (lead(lid)["custom_field_values"] or {}).get(CF_OBS) or ""
        set_cf(lid, CF_OBS, (atual + "\n" if atual else "") + a[2])
        print("OBS OK", a[1])
    elif cmd == "timing":
        set_cf(lead_id(a[1]), CF_TIMING, a[2]); print("TIMING OK", a[1])
    elif cmd == "retorno":
        lid = lead_id(a[1])
        iso = (datetime.strptime(a[2], "%Y-%m-%dT%H:%M") + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:00+00:00")  # Brasília -> UTC
        ja = api("GET", f"scheduled_activities?select=id&lead_id=eq.{lid}&kind=eq.return&status=eq.pending"
                        f"&scheduled_at=eq.{urllib.parse.quote(iso)}")
        if ja:
            print("RETORNO já existia", a[1], a[2]); return
        u, o = eu()
        api("POST", "scheduled_activities", {"org_id": o, "lead_id": lid, "user_id": u, "channel": "phone",
                                             "scheduled_at": iso, "notes": a[3] if len(a) > 3 else None,
                                             "status": "pending", "kind": "return"})
        print("RETORNO OK", a[1], a[2])
    elif cmd == "nota_ligacao":
        lid = lead_id(a[1])
        c = api("GET", f"calls?select=id,started_at,duration_seconds&lead_id=eq.{lid}&order=duration_seconds.desc,started_at.desc&limit=1")
        if not c:
            sys.exit("Nenhuma ligação vinculada a esse lead. Rode 'vincular' antes.")
        api("PATCH", f"calls?id=eq.{c[0]['id']}", {"notes": a[2], "is_important": True})
        print("NOTA OK", a[1], c[0]["started_at"][:16])
    elif cmd == "ver":
        l = lead(lead_id(a[1]))
        cf = l.pop("custom_field_values") or {}
        print(json.dumps(l, ensure_ascii=False, indent=1)); print("OBS:", cf.get(CF_OBS)); print("TIMING:", cf.get(CF_TIMING))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
