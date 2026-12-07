#!/usr/bin/env python3
"""Gera historico_card.json ({linha_base: texto}) para o card mostrar o histórico do lead acima da abertura.

Fonte: registro da API4COM (sistema/historico.py atualizar → dados/historico_ligacoes.csv), somando os números do lead.
Grava em listas/<lista>/historico_card.json (a lista em uso vem de PASTA_LISTA ou dados/lista_atual.txt).
Os lançadores rodam este script a cada 60 s junto do discador.
"""
import csv, json, subprocess, sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from config import RAIZ, pasta_lista

PASTA = pasta_lista()
if not PASTA:
    sys.exit("Sem lista em uso (PASTA_LISTA ou dados/lista_atual.txt).")
FRENTE = PASTA.name

subprocess.run([sys.executable, str(RAIZ / "sistema" / "historico.py"), "atualizar"], cwd=RAIZ, capture_output=True, timeout=120)


def causa(dur, c):
    if dur >= 15:
        m, s = divmod(dur, 60)
        return f"atendeu {m} min" if m else f"atendeu {s}s"
    return {"NUMBER_CHANGED": "nº mudou", "UNALLOCATED_NUMBER": "nº não existe", "USER_BUSY": "ocupado",
            "NO_ANSWER": "não atendeu", "ORIGINATOR_CANCEL": "não atendeu", "NO_USER_RESPONSE": "não atendeu",
            "RECOVERY_ON_TIMER_EXPIRE": "não completou", "CALL_REJECTED": "recusou"}.get(c, "não atendeu")


por_lead = defaultdict(list)
tot = defaultdict(lambda: [0, 0, 0])  # ligações, atendidas ≥15 s, maior duração (todas as do registro, não só as 5 últimas)
for r in csv.DictReader(open(RAIZ / "dados" / "historico_ligacoes.csv", encoding="utf-8")):
    if r["frente"] != FRENTE or not r["linha"]:
        continue
    t_ = tot[r["linha"].split(".")[0]]
    t_[0] += int(r["ligacoes"] or 0); t_[1] += int(r["completadas_15s"] or 0); t_[2] = max(t_[2], int(r["maior_duracao_s"] or 0))
    for t in (r["ultimas_5"] or "").split(" | "):
        p = t.split()
        if len(p) >= 4:  # "12-01 15:27 28s NORMAL_CLEARING"
            por_lead[r["linha"].split(".")[0]].append((p[0], p[1], int(p[2].rstrip("s") or 0), p[3]))

hoje = datetime.now().strftime("%m-%d")
out = {}
for lead, ls in por_lead.items():
    ls.sort()
    dias = len({d for d, _, _, _ in ls})
    atend = [x for x in ls if x[2] >= 15]
    n_hoje = sum(1 for x in ls if x[0] == hoje)
    ult = ", ".join(f"{d[3:]}/{d[:2]} {h} {causa(s, c)}" for d, h, s, c in ls[-3:])
    n, a, mx = tot[lead]
    partes = [f"{n} {'ligações' if n != 1 else 'ligação'} em {dias} {'dias' if dias != 1 else 'dia'}",
              f"{a} {'atendidas' if a != 1 else 'atendida'}" + (f" (máx {mx // 60} min)" if a and mx >= 60 else ""),
              f"hoje: {n_hoje}"]
    out[lead] = {"resumo": " · ".join(partes), "ultimas": ult}

tmp = PASTA / "historico_card.tmp"
tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
tmp.replace(PASTA / "historico_card.json")
print(f"{len(out)} leads com histórico")
