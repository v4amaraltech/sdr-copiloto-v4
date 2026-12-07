#!/usr/bin/env python3
"""Baixa e transcreve (local, faster-whisper) as gravações das ligações atendidas do ramal do SDR.

Uso (Windows): .venv\\Scripts\\python.exe sistema\\transcrever.py [dur_minima=15]   (com PASTA_LISTA=<pasta da lista>)
Saída: gravacoes/<numero>_<hora>.mp3 e .txt ; imprime 'TRANSCRITO <arquivo>' para cada novo.
"""
import os, sys, urllib.request
from pathlib import Path
import discador_api4com as d

BASE = Path(os.environ.get("PASTA_LISTA") or Path(__file__).resolve().parent).resolve()
PASTA = BASE / "gravacoes"
PASTA.mkdir(exist_ok=True)
DUR_MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 15
_modelo = None


def modelo():
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel("small", device="cpu", compute_type="int8")
    return _modelo


for c in d.listar_cdr():
    if (c.get("duration") or 0) < DUR_MIN or not c.get("record_url"):
        continue
    base = PASTA / f"{c['to']}_{c['started_at'][:19].replace(':', '')}"
    txt = base.with_suffix(".txt")
    if txt.exists():
        continue
    mp3 = base.with_suffix(".mp3")
    if not mp3.exists():
        req = urllib.request.Request(c["record_url"], headers={"Authorization": d.TOKEN})
        try:
            mp3.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:
            print(f"ERRO_DOWNLOAD {c['to']} {e}", flush=True)
            continue
    segs, _ = modelo().transcribe(str(mp3), language="pt", vad_filter=True)
    texto = "\n".join(f"[{s.start:5.0f}s] {s.text.strip()}" for s in segs)
    txt.write_text(f"para={c['to']} inicio={c['started_at']} dur={c['duration']}s\n{texto}\n", encoding="utf-8")
    print(f"TRANSCRITO {txt.name}", flush=True)


# ---- caixa postal / operadora: devolve o lead para a fila (até 3 tentativas) ----
import csv, re
MAQUINA = re.compile(r"n[ãa]o est[áa] dispon[íi]vel|ap[óo]s o sinal|deix(e|ou) (uma |outra |sua )?mensagem|caixa postal|"
                     r"tente (novamente|normalmente|mais tarde)|n[ãa]o consegui|fora da [áa]rea|desligado|"
                     r"n[ãa]o pode atender|n[ãa]o atende|grave seu recado|encaminhada|voicemail|whitemail", re.I)
base_dir = BASE
fila = {}
_fila = base_dir / "fila_completa.csv"
if not _fila.exists():  # 01/12: sem este arquivo a transcrição quebrava logo depois de transcrever
    _outras = sorted(base_dir.glob("fila*.csv"))
    _fila = _outras[0] if _outras else None
for r in (csv.DictReader(open(_fila, encoding="utf-8")) if _fila else []):
    dig = "".join(ch for ch in r["telefone"] if ch.isdigit())
    if len(dig) >= 8:
        fila.setdefault(dig[-8:], r["linha"])
tent = {}
for r in (csv.DictReader(open(base_dir / "resultados.csv", encoding="utf-8")) if (base_dir / "resultados.csv").exists() else []):
    tent[r["linha"]] = tent.get(r["linha"], 0) + 1
ret = base_dir / "retornos.csv"
if not ret.exists() or not ret.read_text(encoding="utf-8").startswith("linha"):  # 01/12: sem cabeçalho dava KeyError
    ret.write_text("linha,hora,feito\n" + (ret.read_text(encoding="utf-8") if ret.exists() else ""), encoding="utf-8")
ja = {(r["linha"], r.get("origem", "")) for r in csv.DictReader(open(ret, encoding="utf-8"))} if ret.exists() else set()
marc = base_dir / "gravacoes" / ".maquina_tratados"
tratados = set(marc.read_text().split()) if marc.exists() else set()
for txt in sorted(PASTA.glob("*.txt")):
    if txt.name in tratados:
        continue
    linhas = txt.read_text(encoding="utf-8").splitlines()
    corpo = " ".join(linhas[1:])
    falas = [l for l in linhas[1:] if l.strip()]
    inicio_txt = " ".join(falas[:2])
    TRIAGEM = re.compile(r"disser (o )?seu nome|poderei ver se|permane[çc]a na linha|motivo da (sua )?liga[çc][ãa]o", re.I)
    CAIXA = re.compile(r"n[ãa]o est[áa] dispon[íi]vel|ap[óo]s o sinal|grave (sua|seu) (mensagem|recado)|caixa postal", re.I)
    TRIAGEM = re.compile(r"disser (o )?seu nome|poderei ver se|permane[çc]a na linha|motivo da (sua )?liga[çc][ãa]o", re.I)
    SAUDA = re.compile(r"\b(al[ôo]|oi|quem fala|pois n[ãa]o|sim|fala|bom dia|boa tarde)\b", re.I)
    maquina = (not falas) or (len(falas) <= 3 and not SAUDA.search(corpo)) or (TRIAGEM.search(corpo) and not SAUDA.search(corpo)) or bool(CAIXA.search(corpo)) or bool(MAQUINA.search(inicio_txt)) or \
        ((MAQUINA.search(corpo) or TRIAGEM.search(corpo)) and len(falas) <= 5)
    # o SDR só se apresenta quando uma pessoa atende: apresentação = conversa (mesmo após filtro de chamadas)
    APRESENTOU = re.compile(r"\bv ?4\b|v4 ?com|gerente|matriz", re.I)
    if APRESENTOU.search(corpo):
        maquina = False
    # ligação longa (>= 60 s) = conversa, mesmo se a gravação só pegou o filtro de chamadas
    _d = re.search(r"dur=(\d+)s", linhas[0] if linhas else "")
    if _d and int(_d.group(1)) >= 60 and not CAIXA.search(corpo):  # filtro + caixa postal longa não conta como conversa
        maquina = False
    linha = fila.get(txt.name.split("_")[0][-8:])
    if maquina and linha:
        if tent.get(linha, 0) < 3:
            with open(ret, "a", encoding="utf-8") as fh:
                fh.write(f"{linha},,\n")
            print(f"MAQUINA_REFILA L{linha} {txt.name} (tentativas={tent.get(linha,0)})", flush=True)
        else:
            print(f"MAQUINA_FIM L{linha} {txt.name} (3 tentativas)", flush=True)
    elif linha and linha in (set(open(base_dir / "numero_errado.txt", encoding="utf-8").read().split()) if (base_dir / "numero_errado.txt").exists() else set()):
        print(f"NUMERO_ERRADO L{linha} {txt.name} (só este número sai; lead segue nos outros)", flush=True)
    elif linha:
        with open(base_dir / "nao_ligar.txt", "a", encoding="utf-8") as fh:
            fh.write(f"{linha.split('.')[0]}\n")
        print(f"HUMANO L{linha} {txt.name} (bloqueado p/ novas ligações)", flush=True)
    tratados.add(txt.name)
marc.write_text("\n".join(sorted(tratados)))
