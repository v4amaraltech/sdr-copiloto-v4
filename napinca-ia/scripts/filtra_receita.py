"""NaPinça.IA — filtra a base aberta de CNPJ da Receita.

Baixa um zip por vez, filtra na hora e apaga o zip.
Saída: dados/receita_filtrada.csv (só CNPJs dos segmentos, ativos, matriz,
porte "Demais" e até 2 sócios). Não guarda nome nem CPF de sócio, só a contagem.
"""
import csv, io, os, subprocess, sys, zipfile, json

MES = "2026-11"
BASE = f"https://arquivos.receitafederal.gov.br/public.php/dav/files/gn672Ad4CF8N6TK/Dados/Cadastros/CNPJ/{MES}/"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dados")
TMP = os.path.join(ROOT, "tmp")
os.makedirs(TMP, exist_ok=True)

CNAES = {
    "8630504": "odonto",
    "8630501": "clinica_cirurgica",
    "8630502": "clinica_exames",
    "8630503": "clinica_consultas",
    "8630599": "ambulatorial_outros",
    "8610101": "hospital",
    "9602502": "estetica",
    "8650002": "nutricao",
    "8720499": "dependencia_quimica",
    "8720401": "centro_psicossocial",
}

csv.field_size_limit(10**9)


def log(*a):
    print(*a, flush=True)


def baixar(nome):
    dest = os.path.join(TMP, nome)
    if os.path.exists(dest):
        try:
            zipfile.ZipFile(dest).close()
            log("já baixado", nome)
            return dest
        except zipfile.BadZipFile:
            os.remove(dest)
    log("baixando", nome)
    subprocess.run(["curl", "-s", "-L", "--retry", "5", "--retry-delay", "10", "-o", dest, BASE + nome], check=True)
    return dest


def linhas(zpath):
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            with z.open(info) as f:
                txt = (l.replace("\0", "") for l in io.TextIOWrapper(f, encoding="latin-1"))
                for row in csv.reader(txt, delimiter=";", quotechar='"'):
                    yield row


def etapa(nome_base, fn):
    for i in range(10):
        p = baixar(f"{nome_base}{i}.zip")
        n = 0
        for row in linhas(p):
            fn(row)
            n += 1
        os.remove(p)
        log(nome_base, i, "linhas", n)


# 1) Estabelecimentos: matriz, ativa, CNAE principal no alvo
estab = {}

def f_estab(r):
    if r[3] != "1" or r[5] != "02" or r[11] not in CNAES:
        return
    estab[r[0]] = {
        "cnpj": r[0] + r[1] + r[2], "fantasia": r[4].strip(), "abertura": r[10],
        "cnae": r[11], "seg": CNAES[r[11]], "uf": r[19], "mun": r[20],
        "bairro": r[17].strip(), "email": r[27].strip().lower(),
    }

etapa("Estabelecimentos", f_estab)
log("estabelecimentos no alvo:", len(estab))

# 2) Empresas: porte 05 (Demais)
emp = {}

def f_emp(r):
    if r[0] in estab and r[5] == "05":
        emp[r[0]] = {"razao": r[1].strip(), "natureza": r[2], "capital": r[4]}

etapa("Empresas", f_emp)
log("com porte Demais:", len(emp))

# 3) Sócios: só contagem
socios = {}

def f_soc(r):
    if r[0] in emp:
        socios[r[0]] = socios.get(r[0], 0) + 1

etapa("Socios", f_soc)

# 4) Municípios
p = baixar("Municipios.zip")
mun = {r[0]: r[1] for r in linhas(p)}
os.remove(p)

out = os.path.join(ROOT, "receita_filtrada.csv")
n = 0
with open(out, "w", newline="", encoding="utf-8") as fo:
    w = csv.writer(fo)
    w.writerow(["cnpj", "razao_social", "nome_fantasia", "segmento", "cnae", "cidade", "uf", "bairro",
                "abertura", "capital_social", "natureza", "socios", "email"])
    for b, e in emp.items():
        s = socios.get(b, 0)
        if s > 2:
            continue
        x = estab[b]
        w.writerow([x["cnpj"], e["razao"], x["fantasia"], x["seg"], x["cnae"], mun.get(x["mun"], x["mun"]),
                    x["uf"], x["bairro"], x["abertura"], e["capital"], e["natureza"], s, x["email"]])
        n += 1
log("FINAL: empresas com até 2 sócios:", n, "->", out)
