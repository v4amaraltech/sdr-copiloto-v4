"""Ordena dados/receita_filtrada.csv para checagem de anúncios.

Mantém LTDA/S.S./EI/SLU, exclui S.A., cooperativa e associação, exige nome fantasia,
abertura há 2+ anos, e ordena por segmento prioritário e capital social.
Saída: dados/candidatos_receita.json
"""
import csv, json, os, re, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dados")
OK_NAT = {"2062", "2240", "2232", "2135", "2305", "2313", "2321", "2330"}
PESO = {"odonto": 3, "clinica_cirurgica": 3, "estetica": 2, "hospital": 2, "nutricao": 1,
        "dependencia_quimica": 2, "centro_psicossocial": 1, "clinica_consultas": 1,
        "clinica_exames": 1, "ambulatorial_outros": 1}
RUIDO = re.compile(r"\b(LTDA|EIRELI|ME|EPP|S/?S|SS|SOCIEDADE|SIMPLES|SERVICOS?|MEDICOS?|CLINICA|ODONTOLOGIC[AO]S?|E|DE|DA|DO|DOS|DAS)\b")


def limpa(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", RUIDO.sub(" ", re.sub(r"[^A-Z0-9 ]", " ", s))).strip()


rows = []
for r in csv.DictReader(open(os.path.join(ROOT, "receita_filtrada.csv"), encoding="utf-8")):
    if r["natureza"] not in OK_NAT or not r["nome_fantasia"] or r["abertura"] > "20241126":
        continue
    try:
        cap = float(r["capital_social"].replace(",", "."))
    except ValueError:
        cap = 0
    r["capital"] = cap
    r["busca"] = limpa(r["nome_fantasia"]) or limpa(r["razao_social"])
    if len(r["busca"]) < 4:
        continue
    r["score"] = PESO.get(r["segmento"], 1) * 10 + min(cap, 2_000_000) / 200_000
    rows.append(r)

rows.sort(key=lambda r: -r["score"])
json.dump(rows, open(os.path.join(ROOT, "candidatos_receita.json"), "w"), ensure_ascii=False)
print("candidatos:", len(rows))
from collections import Counter
print(Counter(r["segmento"] for r in rows).most_common())
for r in rows[:10]:
    print(r["cnpj"], r["nome_fantasia"], r["cidade"], r["uf"], r["segmento"], r["capital"], r["socios"])
