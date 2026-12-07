#!/usr/bin/env python3
"""Coleta o dia de trabalho do SDR e gera painel/AAAA-MM-DD.json + .md (base do relatório das 7h30).

Fontes:
- Enriquece AI (tabela calls, ramal do .env): TODAS as ligações do dia, inclusive as feitas pelo Power Dialer
  do Enriquece, com duração, conexão e transcrição. Precisa do Chrome do SDR aberto e logado (sistema/enriquece.py).
- Discador local (resultados.csv de cada pasta): tentativas, causas de desligamento, número morto.
- Retornos agendados no Enriquece (pendentes e vencidos).

Uso: python sistema/painel_diario.py [AAAA-MM-DD]   (padrão: hoje). Saída em dados/painel/.
"""
import csv, json, re, sys, collections
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "sistema"))
OUT = RAIZ / "dados" / "painel"
OUT.mkdir(parents=True, exist_ok=True)
DIA = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("%Y-%m-%d")
FRENTES = {p.name: p for p in sorted((RAIZ / "listas").iterdir()) if p.is_dir() and p.name != "exemplo"}  # uma frente por lista


def local_brt(iso_utc):
    return datetime.strptime(iso_utc[:19], "%Y-%m-%dT%H:%M:%S") - timedelta(hours=3)


def discador():
    out = {}
    for nome, p in FRENTES.items():
        f = p / "resultados.csv"
        if not f.exists():
            continue
        rs = [r for r in csv.DictReader(open(f, encoding="utf-8")) if (r.get("hora") or "").startswith(DIA)]
        if not rs:
            continue
        causas = collections.Counter(r["hangup_cause"] for r in rs)
        out[nome] = {"tentativas": len(rs), "leads": len({r["linha"].split(".")[0] for r in rs}),
                     "numero_morto": causas["NUMBER_CHANGED"] + causas["UNALLOCATED_NUMBER"],
                     "causas": dict(causas.most_common(8))}
    return out


def enriquece():
    try:
        import enriquece as E
        ini = (datetime.strptime(DIA, "%Y-%m-%d") + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S")
        fim = (datetime.strptime(DIA, "%Y-%m-%d") + timedelta(days=1, hours=3)).strftime("%Y-%m-%dT%H:%M:%S")
        calls = E.api("GET", f"calls?select=id,lead_id,destination,started_at,duration_seconds,connected,status,hangup_cause,"
                             f"transcription,notes&origin=eq.{E.RAMAL}&started_at=gte.{ini}&started_at=lt.{fim}&order=started_at")
        ids = sorted({c["lead_id"] for c in calls if c["lead_id"]})
        nomes = {}
        for i in range(0, len(ids), 80):
            for l in E.api("GET", "leads?select=id,nome_fantasia,canal,lead_source,status&id=in.(" + ",".join(ids[i:i + 80]) + ")"):
                nomes[l["id"]] = l
        ret = E.api("GET", f"scheduled_activities?select=lead_id,scheduled_at,notes,status&user_id=eq.{E.eu()[0]}&kind=eq.return"
                           f"&status=eq.pending&order=scheduled_at")
        for r in ret:
            l = nomes.get(r["lead_id"]) or (E.api("GET", f"leads?select=id,nome_fantasia&id=eq.{r['lead_id']}") or [{}])[0]
            r["lead"] = l.get("nome_fantasia")
            r["quando"] = local_brt(r["scheduled_at"]).strftime("%d/%m %H:%M")
        return calls, nomes, ret
    except SystemExit as e:
        return None, {}, [{"erro": str(e)}]
    except Exception as e:  # sem Chrome/sessão: segue só com o discador local
        return None, {}, [{"erro": repr(e)}]


def main():
    disc = discador()
    calls, nomes, ret = enriquece()
    dados = {"dia": DIA, "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"), "discador_local": disc, "retornos_pendentes": ret}
    md = [f"# Painel do dia {DIA}", ""]
    if calls is not None:
        por_hora = collections.Counter(local_brt(c["started_at"]).hour for c in calls)
        conectadas = [c for c in calls if c.get("connected")]
        maquina = re.compile(r"correio de voz|caixa postal|ap[óo]s o sinal|grave (a |o )?(sua|seu)|n[ãa]o est[áa] dispon[íi]vel|"
                             r"permane[çc]a na linha|motivo da (sua )?liga[çc][ãa]o", re.I)
        conversas = [c for c in calls if (c.get("duration_seconds") or 0) >= 45
                     and not maquina.search((c.get("transcription") or "")[:250])]
        dados_caixa = sum(1 for c in calls if maquina.search((c.get("transcription") or "")[:250]))
        fala_min = round(sum(c.get("duration_seconds") or 0 for c in calls) / 60, 1)
        horas = sorted(local_brt(c["started_at"]) for c in calls)
        janela = f"{horas[0]:%H:%M}–{horas[-1]:%H:%M}" if horas else "—"
        gaps = [(b - a).total_seconds() / 60 for a, b in zip(horas, horas[1:])]
        pausas = [f"{a:%H:%M} (+{int(g)} min)" for a, g in zip(horas, gaps) if g >= 20]
        por_frente = collections.Counter((nomes.get(c["lead_id"], {}).get("canal") or "sem lead vinculado") for c in calls)
        dados["enriquece"] = {"ligacoes": len(calls), "conectadas": len(conectadas), "conversas_45s": len(conversas),
                              "minutos_em_linha": fala_min, "janela": janela, "pausas_20min": pausas,
                              "por_hora": dict(sorted(por_hora.items())), "por_suborigem": dict(por_frente)}
        dados["conversas"] = [{"hora": local_brt(c["started_at"]).strftime("%H:%M"), "dur": c["duration_seconds"],
                               "lead": nomes.get(c["lead_id"], {}).get("nome_fantasia"), "nota": c.get("notes"),
                               "transcricao": (c.get("transcription") or "")[:1500]} for c in conversas]
        dados["enriquece"]["caixa_postal_ou_filtro"] = dados_caixa
        md += [f"- Ligações: **{len(calls)}** | conectadas: {len(conectadas)} | caixa postal/filtro: {dados_caixa} | conversas reais ≥45 s: **{len(conversas)}**",
               f"- Minutos em linha: {fala_min} | janela de discagem: {janela}",
               f"- Pausas ≥20 min: {', '.join(pausas) or 'nenhuma'}",
               f"- Ligações por hora: {dict(sorted(por_hora.items()))}",
               f"- Por sub-origem: {dict(por_frente)}", ""]
    else:
        md += ["- Enriquece indisponível (Chrome fechado ou sessão expirada): só dados do discador local.", ""]
    for nome, d in disc.items():
        md.append(f"- Discador {nome}: {d['tentativas']} tentativas, {d['leads']} leads, número morto {d['numero_morto']}")
    md += ["", "## Retornos pendentes"] + [f"- {r.get('quando')} {r.get('lead')} — {r.get('notes') or ''}" for r in ret if "erro" not in r]
    if calls is not None:
        md += ["", "## Conversas do dia"]
        for c in dados["conversas"]:
            md += [f"### {c['hora']} · {c['lead']} · {c['dur']} s", (c["nota"] or ""), c["transcricao"], ""]
    (OUT / f"{DIA}.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / f"{DIA}.md").write_text("\n".join(md), encoding="utf-8")
    print(OUT / f"{DIA}.md")


if __name__ == "__main__":
    main()
