#!/usr/bin/env python3
"""Histórico de ligações por lead (fonte: API4COM, o seu ramal) — contexto antes de religar.

Uso:
  python historico.py atualizar          # baixa todas as ligações do ramal e refaz o índice (historico_ligacoes.csv)
  python historico.py <busca>            # busca por nome, empresa, telefone ou linha (ex.: "maria", "11999998888", "L8")
  python historico.py resumo             # visão geral: quantos leads, quantos esgotados, quem não é ligado há X dias

Cada linha do índice = 1 telefone: nome/empresa/frente, nº de ligações, quantas completaram (≥15 s),
maior duração, primeira e última ligação, dias desde a última, últimas 5 tentativas.
"""
import csv, json, re, sys, urllib.parse, collections
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent          # raiz do kit
(RAIZ / "dados").mkdir(exist_ok=True)
CACHE = RAIZ / "dados" / "historico_cache.json"
INDICE = RAIZ / "dados" / "historico_ligacoes.csv"
FRENTES = {p.name: p for p in sorted((RAIZ / "listas").glob("*")) if p.is_dir()}  # cada pasta em listas\ é uma frente


def d8(s):
    return re.sub(r"\D", "", str(s or ""))[-8:]


def baixar():
    import discador_api4com as d
    rows = []
    for skip in range(0, 100000, 1000):
        f = json.dumps({"where": {"from": d.RAMAL}, "order": "started_at DESC", "limit": 1000, "skip": skip})
        st, js = d.req("GET", "/calls?filter=" + urllib.parse.quote(f), timeout=60)
        lote = js.get("data", []) if isinstance(js, dict) else (js or [])
        rows += [{k: c.get(k) for k in ("to", "started_at", "duration", "hangup_cause", "record_url")} for c in lote]
        if len(lote) < 1000:
            break
    if not rows and CACHE.exists():  # API devolveu vazio (ou 2 atualizações ao mesmo tempo): mantém o último índice bom
        return json.loads(CACHE.read_text(encoding="utf-8") or "[]")
    CACHE.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def nomes():
    """telefone(8 dígitos) -> {nome, empresa, frente, linha} a partir das filas locais e do Enriquece."""
    idx = {}
    for frente, p in FRENTES.items():
        for f in sorted(p.glob("fila*.csv")):
            for r in csv.DictReader(open(f, encoding="utf-8")):
                for tel in [r.get("telefone")] + re.findall(r"\d{10,13}", r.get("todos_tel") or ""):
                    if len(d8(tel)) == 8:
                        idx.setdefault(d8(tel), {"nome": (r.get("nome") or r.get("contato") or "").strip(),
                                                 "empresa": (r.get("empresa") or "").strip()[:60],
                                                 "frente": frente, "linha": (r.get("linha") or "").split(".")[0]})
    try:
        import enriquece as E
        for off in range(0, 10000, 1000):
            ls = E.api("GET", f"leads?select=first_name,last_name,nome_fantasia,telefone,phones,canal&assigned_to=eq.{E.eu()[0]}"
                              f"&deleted_at=is.null&offset={off}&limit=1000")
            for l in ls:
                for tel in [l.get("telefone")] + [p.get("numero") if isinstance(p, dict) else p for p in (l.get("phones") or [])]:
                    if len(d8(tel)) == 8:
                        idx.setdefault(d8(tel), {"nome": f"{l.get('first_name') or ''} {l.get('last_name') or ''}".strip(),
                                                 "empresa": (l.get("nome_fantasia") or "")[:60],
                                                 "frente": "Enriquece · " + (l.get("canal") or ""), "linha": ""})
            if len(ls) < 1000:
                break
    except BaseException as e:  # sem Chrome: segue só com as filas locais
        print("(Enriquece indisponível para nomes:", e, ")")
    return idx


def indexar(rows):
    who = nomes()
    por = collections.defaultdict(list)
    for c in rows:
        if c.get("to"):
            por[d8(c["to"])].append(c)
    hoje = datetime.now()
    saida = []
    for k, cs in por.items():
        cs.sort(key=lambda c: c["started_at"])
        ult = datetime.strptime(cs[-1]["started_at"][:19], "%Y-%m-%dT%H:%M:%S")  # API grava hora local com "Z"
        w = who.get(k, {})
        saida.append({
            "telefone": cs[-1]["to"], "nome": w.get("nome", ""), "empresa": w.get("empresa", ""), "frente": w.get("frente", "?"),
            "linha": w.get("linha", ""), "ligacoes": len(cs), "completadas_15s": sum(1 for c in cs if (c["duration"] or 0) >= 15),
            "maior_duracao_s": max((c["duration"] or 0) for c in cs),
            "primeira": cs[0]["started_at"][:16].replace("T", " "), "ultima": cs[-1]["started_at"][:16].replace("T", " "),
            "dias_desde_ultima": (hoje - ult).days, "ultima_causa": cs[-1]["hangup_cause"],
            "ultimas_5": " | ".join(f"{c['started_at'][5:16].replace('T', ' ')} {c['duration'] or 0}s {c['hangup_cause']}" for c in cs[-5:]),
        })
    saida.sort(key=lambda r: r["ultima"], reverse=True)
    with open(INDICE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(saida[0]))
        w.writeheader(); w.writerows(saida)
    return saida


def carregar():
    if not INDICE.exists():
        sys.exit("Rode primeiro: python historico.py atualizar")
    return list(csv.DictReader(open(INDICE, encoding="utf-8")))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "atualizar":
        s = indexar(baixar())
        print(f"{sum(int(r['ligacoes']) for r in s)} ligações · {len(s)} telefones · índice em {INDICE.name}")
        return
    rs = carregar()
    if a[0] == "resumo":
        n = len(rs)
        conv = [r for r in rs if int(r["maior_duracao_s"]) >= 60]
        mortos = [r for r in rs if r["ultima_causa"] in ("NUMBER_CHANGED", "UNALLOCATED_NUMBER")]
        print(f"{n} telefones ligados · {len(conv)} com alguma ligação ≥60 s · {len(mortos)} com número morto na última tentativa")
        print("Por frente:", dict(collections.Counter(r["frente"] for r in rs).most_common()))
        print("Ligações por telefone:", dict(sorted(collections.Counter(min(int(r["ligacoes"]), 6) for r in rs).items())), "(6 = 6+)")
        print("\nConversas ≥60 s sem ligação há 7+ dias (oportunidade de retomar):")
        for r in sorted(conv, key=lambda r: -int(r["dias_desde_ultima"])):
            if int(r["dias_desde_ultima"]) >= 7:
                print(f"  {r['ultima']} ({r['dias_desde_ultima']}d) {r['nome'] or '?'} · {r['empresa']} · {r['telefone']} · maior {r['maior_duracao_s']}s · {r['frente']}")
        return
    q = " ".join(a).lower()
    ql, qd = q.lstrip("l"), re.sub(r"\D", "", q)
    achou = [r for r in rs if q in (r["nome"] + " " + r["empresa"]).lower()
             or (len(qd) >= 8 and d8(qd) == d8(r["telefone"])) or (q.startswith("l") and r["linha"] == ql)]
    for r in achou[:15]:
        print(f"{r['nome'] or '?'} · {r['empresa']} · {r['frente']} {('L' + r['linha']) if r['linha'] else ''} · {r['telefone']}")
        print(f"  {r['ligacoes']} ligações ({r['completadas_15s']} completaram ≥15 s, maior {r['maior_duracao_s']} s) · "
              f"primeira {r['primeira']} · ÚLTIMA {r['ultima']} (há {r['dias_desde_ultima']} dias, {r['ultima_causa']})")
        print(f"  últimas: {r['ultimas_5']}\n")
    if not achou:
        print("Nada encontrado.")


if __name__ == "__main__":
    main()
