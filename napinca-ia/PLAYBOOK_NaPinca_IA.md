# NaPinça.IA — Playbook para o time

Este é o método para garimpar leads "na pinça": clínicas de serviços de saúde e estética que **já anunciam** na Meta e no Google, têm **dono único ou até 2 sócios** e faturam por volta de **R$ 400 mil/mês**. O ciclo de negociação e fechamento delas é curto, de mais ou menos 1 semana e meia.

O documento é para baixar e aplicar. Cada etapa diz **o que fazer, em qual ferramenta e o que sai dela**.

---

## 1. Perfil do lead (ICP)

| Critério | Regra |
|---|---|
| Nicho | **Serviços** de margem alta |
| Segmentos | 1. Odontologia estética e implantes<br>2. Transplante capilar e estética/harmonização<br>3. Cirurgia plástica e cirurgia refrativa/oftalmologia (clínicas próprias)<br>4. Emagrecimento, nutrologia e reabilitação |
| Fora, sempre | **Advocacia e contabilidade** |
| Sociedade | Dono único ou **no máximo 2 sócios** |
| Faturamento | Média de **R$ 400 mil/mês**, aceitando de R$ 250 mil a R$ 700 mil conforme o nicho |
| Maturidade em anúncio (Meta) | **20 a 50 anúncios ativos**. Abaixo de ~15 costuma ser teste; acima de ~60 costuma ser marca grande ou rede |
| Google | Anunciante verificado com anúncio recente. Anunciar na Meta **e** no Google é o melhor sinal de maturidade |
| Franquias e redes | Marcar e deixar a decisão para a validação. Não são o alvo principal: o franqueado não controla o marketing |
| Cliente V4 | Todo CNPJ passa pela validação V4. Ex-cliente entra na lista **marcado** |

---

## 2. Entrega

**Só a lista.** Nada de buscar decisor, escrever mensagem ou subir para CRM sem comando explícito.

Planilha Google com estas colunas, nesta ordem:

```
EMPRESA | CNPJ | SEGMENTO | Nº ANÚNCIOS META | ANUNCIA NO GOOGLE | FATURAMENTO ESTIMADO | MOTIVO DA ESCOLHA | LINKS
```

- **EMPRESA:** nome fantasia, com cidade/UF entre parênteses.
- **Nº ANÚNCIOS META:** anúncios ativos da página na Biblioteca de Anúncios, no dia da checagem.
- **ANUNCIA NO GOOGLE:** "SIM - ~N anúncios (razão social do anunciante)" ou "Não encontrado".
- **FATURAMENTO ESTIMADO:** valor da Econodata. Enquanto estiver pendente, registre o sinal da Receita (porte, Simples, capital).
- **MOTIVO DA ESCOLHA:** sócios, anúncios, data do criativo mais novo, resultado da validação V4 e qualquer ressalva (ex-cliente, rede, cidade a conferir).
- **LINKS:** link da página do anunciante na Biblioteca de Anúncios da Meta.

---

## 3. Ferramentas

| Ferramenta | Para quê | Custo |
|---|---|---|
| Biblioteca de Anúncios da Meta (facebook.com/ads/library) | Contar anúncios ativos por página | Grátis, sem login |
| Central de Transparência de Anúncios do Google (adstransparency.google.com) | Ver se anuncia no Google (anunciante verificado = razão social) | Grátis |
| Base aberta de CNPJ da Receita Federal | Achar CNPJ, porte, situação, sócios e capital em massa | Grátis (~7,5 GB) |
| BrasilAPI (brasilapi.com.br/api/cnpj/v1/{cnpj}) | Consultar sócios, Simples e capital de um CNPJ avulso | Grátis |
| Econodata (econodata.com.br) | Faturamento estimado | **1 crédito por empresa** |
| Validação V4 (v4company.lovable.app/validacao-cliente) | Saber se é cliente, ex-cliente ou se está livre | Grátis, tem consulta em lote |
| Python 3 | Filtrar a base da Receita | — |

---

## 4. Lições que economizam horas

Cada item custou tempo para descobrir:

1. **Não comece pela Meta para achar o CNPJ.** Clínica com 20 a 50 anúncios quase sempre anuncia para WhatsApp ou Instagram, sem site. Ligar a página do Facebook ao CNPJ pelo nome gera muitos homônimos, e a busca na web quase não acha nada.
2. **Use o funil invertido: CNPJ → anúncio** (seção 5). O CNPJ já vem certo e o faturamento já vem pré-filtrado.
3. **A Meta limita consultas em sequência.** Depois de ~500 consultas rápidas ela começa a devolver resultado vazio (contagem 0). Espaçe as consultas em cerca de 1,5 s, ou mais. O bloqueio passa em 30 a 60 minutos.
4. **A Meta bloqueia requisições fora do navegador** (curl e scripts dão 403). Rode os scripts no console do navegador, com a página da Biblioteca de Anúncios aberta.
5. **A Econodata gratuita tem limite.** Depois de ~65 buscas por nome a conta trava inteira, inclusive o desbloqueio de faturamento. Use a Econodata **só para faturamento dos finalistas**. Sócios, Simples e capital vêm grátis pela BrasilAPI ou pela base da Receita.
6. **Login do Google não funciona em navegador embutido** (dá erro 400). Use o Chrome normal.
7. **Porte "Demais" na Receita** significa que a empresa declarou faturar acima de R$ 4,8 milhões/ano (cerca de R$ 400 mil/mês). É autodeclarado e pode estar desatualizado, então serve como pré-filtro, não como prova.
8. **Confirme a cidade.** O nome bate e a cidade não? É outra empresa. Confira no texto do anúncio (a cidade costuma aparecer) ou na razão social do anunciante no Google.
9. **Salve os resultados em arquivo durante o processo.** Fechar a aba do navegador apaga o que estava em memória.

---

## 5. Passo a passo (funil invertido)

### Visão geral

```
Base da Receita (todos os CNPJs)
  → filtro: CNAE dos segmentos + ativa + matriz + porte "Demais" + até 2 sócios
  → ~50 mil empresas → ~12 mil candidatas priorizadas
  → Meta: busca pelo nome fantasia, página com 20–50 anúncios
  → confirmar cidade
  → validação V4
  → Google (razão social)
  → Econodata (faturamento) só nos finalistas
  → planilha
```

Rendimento real: cada lote de **~150 a 200 empresas** checadas na Meta rende **5 a 10 leads** confirmados e leva **~20 minutos**.

---

### Etapa 1 — Baixar e filtrar a base da Receita

**Onde:** no seu computador, com Python 3.
**Espaço:** ~3 GB livres. O script baixa um arquivo por vez e apaga depois de filtrar.
**Tempo:** 30 a 45 minutos.

1. Crie uma pasta, por exemplo `~/napinca-ia/`, com as subpastas `scripts/` e `dados/`.
2. Confira o mês mais recente disponível na Receita:
   ```bash
   curl -s -X PROPFIND -u "gn672Ad4CF8N6TK:" -H "Depth: 1" "https://arquivos.receitafederal.gov.br/public.php/webdav/Dados/Cadastros/CNPJ/" | grep -o 'CNPJ/20[0-9-]*/' | sort | tail -1
   ```
   O resultado é algo como `CNPJ/2026-11/`. Ajuste a variável `MES` no script.
3. Salve o script abaixo como `scripts/filtra_receita.py` e rode em segundo plano:
   ```bash
   cd ~/napinca-ia && nohup python3 -u scripts/filtra_receita.py > dados/filtra_log.txt 2>&1 &
   ```
4. Acompanhe com `tail -f dados/filtra_log.txt`. No fim, o log mostra `FINAL: empresas com até 2 sócios: N`.

**Saída:** `dados/receita_filtrada.csv`. Na rodada de nov/2026 foram 894.961 estabelecimentos nos CNAEs, 66.279 com porte "Demais" e 50.560 com até 2 sócios.

```python
"""NaPinça.IA — filtra a base aberta de CNPJ da Receita.

Baixa um zip por vez, filtra na hora e apaga o zip.
Saída: dados/receita_filtrada.csv (só CNPJs dos segmentos, ativos, matriz,
porte "Demais" e até 2 sócios). Não guarda nome nem CPF de sócio, só a contagem.
"""
import csv, io, os, subprocess, zipfile

MES = "2026-11"  # ajuste para o mês mais recente
BASE = f"https://arquivos.receitafederal.gov.br/public.php/dav/files/gn672Ad4CF8N6TK/Dados/Cadastros/CNPJ/{MES}/"
ROOT = os.path.expanduser("~/napinca-ia/dados")
TMP = os.path.join(ROOT, "tmp")
os.makedirs(TMP, exist_ok=True)

CNAES = {
    "8630504": "odonto",                # odontologia
    "8630501": "clinica_cirurgica",     # ambulatorial com procedimentos cirúrgicos
    "8630502": "clinica_exames",
    "8630503": "clinica_consultas",
    "8630599": "ambulatorial_outros",
    "8610101": "hospital",              # hospitais de olhos, hospital-dia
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
                # a base tem caracteres nulos; sem isso o leitor de CSV quebra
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


# 1) Estabelecimentos: matriz (1), ativa (02), CNAE principal no alvo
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

# 2) Empresas: porte 05 = "Demais" (declarou > R$ 4,8 mi/ano)
emp = {}

def f_emp(r):
    if r[0] in estab and r[5] == "05":
        emp[r[0]] = {"razao": r[1].strip(), "natureza": r[2], "capital": r[4]}

etapa("Empresas", f_emp)
log("com porte Demais:", len(emp))

# 3) Sócios: só a contagem
socios = {}

def f_soc(r):
    if r[0] in emp:
        socios[r[0]] = socios.get(r[0], 0) + 1

etapa("Socios", f_soc)

# 4) Municípios (código -> nome)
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
```

---

### Etapa 2 — Priorizar e montar lotes

**Onde:** Python, na mesma pasta.

Esta etapa tira S.A., cooperativas, associações, empresas sem nome fantasia ou abertas há menos de 2 anos, franquias conhecidas e áreas fora do ICP (radiologia, laboratório, oncologia etc.). Também ordena pelos segmentos prioritários e pelo capital social.

Salve como `scripts/lote.py` e rode `python3 scripts/lote.py 1` para o lote 1, `python3 scripts/lote.py 2` para o lote 2 e assim por diante. O script imprime a linha `window.__L=[...]`, que você cola no console na Etapa 3.

```python
import csv, json, os, re, sys, unicodedata

ROOT = os.path.expanduser("~/napinca-ia/dados")
TAM = 150                         # empresas por lote
n_lote = int(sys.argv[1]) if len(sys.argv) > 1 else 1

OK_NAT = {"2062", "2240", "2232", "2135", "2305", "2313", "2321", "2330"}  # LTDA, S.S., EI, SLU...
PESO = {"odonto": 3, "clinica_cirurgica": 3, "estetica": 2, "hospital": 2, "dependencia_quimica": 2,
        "nutricao": 1, "clinica_consultas": 1, "clinica_exames": 1, "ambulatorial_outros": 1}
FRANQ = re.compile(r"LIKE ODONTO|SORRIFACIL|SORRIDENT|ORAL SIN|ODONTO ?COMPANY|AMOR ?SAUDE|ODONTOTOP|SORRISUS|"
                   r"ORAL UNIC|ORALDENTS|EMAGRECENTRO|HUFF|DR HAIR|STANLEY|MAIS CABEL|ORTHOPRIDE|DENTZ|SOUSMILE|"
                   r"ODONTOCLEAN|ODONTOCLINIC|ORTHODONTIC|ORAL CENTER|VIVA ODONTO|ESPACO LASER|DEPIL")
FORA = re.compile(r"RADIOLOG|DIAGNOS|IMAGEM|LABORAT|DIALISE|ONCO|GESTAO|SOLUCOES|ASSISTENCIA|PLANTONIST|"
                  r"ANESTES|HOSPITALAR|COOP|CARDIO|ORTOPED|UROLOG|PSIQ|NEURO|FISIO|PEDIATR|GINECO|GASTRO")
ALVO = re.compile(r"DERMA|ESTETI|PLASTIC|CAPILAR|HAIR|CABEL|OLHO|OFTALM|VISAO|NUTRO|EMAGREC|OBESID|HARMONIZ|"
                  r"FACE|SORRI|IMPLANT|LASER|PELE|BELEZA|REJUVEN|LONGEV|VASCUL|CIRURG|ODONT|DENT")
RUIDO = re.compile(r"\b(LTDA|EIRELI|ME|EPP|S/?S|SS|SOCIEDADE|SIMPLES|SERVICOS?|MEDICOS?|CLINICA|"
                   r"ODONTOLOGIC[AO]S?|E|DE|DA|DO|DOS|DAS)\b")

def limpa(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", RUIDO.sub(" ", re.sub(r"[^A-Z0-9 ]", " ", s))).strip()

rows = []
for r in csv.DictReader(open(os.path.join(ROOT, "receita_filtrada.csv"), encoding="utf-8")):
    if r["natureza"] not in OK_NAT or not r["nome_fantasia"] or "*" in r["nome_fantasia"]:
        continue
    if r["abertura"][:4] > "2024":                       # 2+ anos de empresa
        continue
    txt = r["nome_fantasia"] + " " + r["razao_social"]
    if FRANQ.search(txt.upper()) or FORA.search(txt.upper()):
        continue
    if r["segmento"] in ("clinica_consultas", "clinica_exames", "ambulatorial_outros", "hospital") \
            and not ALVO.search(limpa(txt)):
        continue
    busca = " ".join((limpa(r["nome_fantasia"]) or limpa(r["razao_social"])).split()[:4])
    if len(busca) < 6:
        continue
    try:
        cap = float(r["capital_social"].replace(",", "."))
    except ValueError:
        cap = 0
    r["busca"] = busca
    r["score"] = PESO.get(r["segmento"], 1) * 10 + min(cap, 2_000_000) / 200_000
    rows.append(r)

rows.sort(key=lambda r: -r["score"])
vistos, fila = set(), []
for r in rows:
    if r["busca"] in vistos:
        continue
    vistos.add(r["busca"])
    fila.append([r["cnpj"], r["busca"]])

lote = fila[(n_lote - 1) * TAM: n_lote * TAM]
json.dump(lote, open(os.path.join(ROOT, f"lote_{n_lote}.json"), "w"), ensure_ascii=False)
print(f"// lote {n_lote}: {len(lote)} empresas")
print("window.__L=" + json.dumps(lote, ensure_ascii=False, separators=(",", ":")) + ";")
```

> **Divisão do trabalho no time:** cada pessoa pega números de lote diferentes (a pessoa A faz os lotes 1–5, a B os lotes 6–10 etc.) para ninguém checar a mesma empresa duas vezes.

---

### Etapa 3 — Checar na Meta (Biblioteca de Anúncios)

**Onde:** Chrome comum, sem login no Facebook.
**Tempo:** ~20 minutos por lote de 150.

1. Abra: `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=all`
2. Abra o console do navegador: **Cmd+Option+J** no Mac ou **Ctrl+Shift+J** no Windows.
3. Cole a linha `window.__L=[...]` que a Etapa 2 imprimiu e tecle Enter.
4. Cole o script abaixo e tecle Enter. Ele roda sozinho e mostra o progresso no console.
5. **Não feche a aba** enquanto ele roda.
6. No fim, ele copia os acertos para a área de transferência. Cole num arquivo `dados/lote_N_hits.txt`. Se a cópia falhar, rode `copy(window.__saida)` no console.

```javascript
(async () => {
  const N = s => s.normalize('NFKD').replace(/[̀-ͯ]/g, '').toUpperCase()
                  .replace(/[^A-Z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
  const STOP = new Set(['ODONTOLOGIA','CENTRO','INSTITUTO','HOSPITAL','CLINICA','CLINIC','MEDICA','MEDICINA',
    'DR','DRA','OLHOS','ORAL','DENTAL','SAUDE','DE','DA','DO','INTEGRADA','COMPLETA','ESPECIALIZADA','PREMIUM']);
  const espera = ms => new Promise(r => setTimeout(r, ms));

  // 1) acha páginas cujo nome contém todas as palavras relevantes do nome fantasia
  const acha = async q => {
    const t = await (await fetch('/ads/library/?active_status=active&ad_type=all&country=BR&q=' +
      encodeURIComponent(q) + '&search_type=keyword_unordered&media_type=all')).text();
    if (/captcha_required":true/.test(t)) return 'CAPTCHA';
    const toks = N(q).split(' ').filter(w => w.length >= 3 && !STOP.has(w));
    const o = {};
    for (const x of t.matchAll(/"page_name":"((?:[^"\\]|\\.)*)"/g)) {
      const pre = t.substring(Math.max(0, x.index - 1500), x.index);
      const ids = [...pre.matchAll(/"page_id":"(\d+)"/g)];
      if (!ids.length) continue;
      let n = x[1]; try { n = JSON.parse('"' + n + '"'); } catch (e) {}
      if (toks.length && toks.every(w => N(n).includes(w))) o[ids[ids.length - 1][1]] = n;
    }
    return o;
  };

  // 2) conta anúncios ativos da página e pega a data do criativo mais novo
  const conta = async id => {
    const t = await (await fetch(`/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=${id}&search_type=page&media_type=all`)).text();
    const d = [...t.matchAll(/"start_date":(\d+)/g)].map(x => +x[1]);
    return { c: +((t.match(/"search_results_connection":\{"count":(\d+)/) || [0, -1])[1]),
             novo: d.length ? new Date(Math.max(...d) * 1000).toISOString().slice(0, 10) : '' };
  };

  window.__saida = [];
  let i = 0;
  for (const [cnpj, q] of window.__L) {
    i++;
    const o = await acha(q);
    if (o === 'CAPTCHA') { console.warn('Meta pediu captcha. Pare e tente em 1 hora.'); break; }
    for (const [id, nome] of Object.entries(o).slice(0, 3)) {
      await espera(1400);
      const r = await conta(id);
      if (r.c === 0 && i > 50) console.warn('Contagem 0: pode ser limite da Meta. Se repetir, pare.');
      if (r.c >= 18 && r.c <= 60) {
        const linha = `${cnpj}\t${q}\t${nome}\t${id}\t${r.c}\t${r.novo}`;
        window.__saida.push(linha);
        console.log('ACERTO', linha);
      }
    }
    if (i % 10 === 0) console.log(`progresso ${i}/${window.__L.length}`);
    await espera(1600);
  }
  const txt = 'cnpj\tbusca\tpagina\tpage_id\tanuncios\tcriativo_mais_novo\n' + window.__saida.join('\n');
  try { copy(txt); console.log('Acertos copiados para a área de transferência.'); } catch (e) {}
  console.log(txt);
})();
```

**Saída:** uma lista de acertos com CNPJ, página, page_id, número de anúncios e data do criativo mais novo.

---

### Etapa 4 — Confirmar a cidade (obrigatório)

O nome pode bater com o de outra clínica, em outra cidade. Para cada acerto:

1. Pegue a cidade do CNPJ no `receita_filtrada.csv`:
   ```bash
   grep 'CNPJ_AQUI' ~/napinca-ia/dados/receita_filtrada.csv
   ```
2. Confira se a página da Meta é da mesma cidade. Duas formas:
   - Abra o link `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=PAGE_ID&search_type=page&media_type=all` e leia o texto dos anúncios. A cidade ou o bairro costuma aparecer.
   - Ou cole no console, na mesma aba da Biblioteca (troque `PAGE_ID` e `CIDADE`, sem acento):
     ```javascript
     (await (await fetch('/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=PAGE_ID&search_type=page&media_type=all')).text()).toUpperCase().includes('CIDADE')
     ```
3. Aplique a regra:
   - **Mesma cidade, ou nome bem único** (ex.: "Dra. Fulana de Tal" com a razão social "DRA FULANA DE TAL LTDA"): **entra**.
   - **Cidade diferente:** **sai**, é homônimo.
   - **Sem como confirmar:** entra com a ressalva "CONFERIR cidade da página".
   - **Página com nome de rede** ("Rede X", várias cidades): entra com a ressalva "pode ser rede".

Referência: em média, de 4 acertos brutos, **2 a 3 se confirmam**.

---

### Etapa 5 — Validação de cliente V4

**Onde:** v4company.lovable.app/validacao-cliente, aba **Consulta em lote**.

1. Cole os CNPJs confirmados, separados por vírgula.
2. Clique em **Consultar todos**.
3. Aplique o resultado:
   - **Cliente ativo:** sai da lista.
   - **Ex-cliente:** entra marcado "ATENÇÃO: EX-CLIENTE V4".
   - **Disponível para prospectar:** entra.

---

### Etapa 6 — Checar o Google Ads

**Onde:** adstransparency.google.com, região **Brasil**.

1. Na busca, digite a **razão social** do CNPJ, ou parte dela.
2. O anunciante verificado aparece com a razão social e "~N anúncios". Exemplo: `INSTITUTO DR.MOZART FERREIRA LTDA · Verificado · ~26 anúncios`.
3. Se não aparecer, tente o nome do médico ou o domínio do site. Para o domínio, use `https://adstransparency.google.com/?region=BR&domain=site.com.br`.
4. Registre:
   - **"SIM - ~N anúncios (RAZÃO SOCIAL)"** quando a razão social bater.
   - **"Provável - conferir"** quando bater só o nome fantasia ou o domínio.
   - **"Não encontrado"** quando nada aparecer.

**Atalho para vários de uma vez:** com a Central de Transparência aberta, cole no console (troque a lista):

```javascript
(async () => {
  const termos = ['RAZAO SOCIAL 1', 'RAZAO SOCIAL 2'];
  const gq = async q => {
    const i = document.querySelector('input[type=text]');
    i.focus(); i.value = ''; i.dispatchEvent(new Event('input', { bubbles: true }));
    await new Promise(r => setTimeout(r, 500));
    i.value = q; i.dispatchEvent(new Event('input', { bubbles: true }));
    i.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, key: 'a' }));
    await new Promise(r => setTimeout(r, 3500));
    return [...document.querySelectorAll('material-select-item, [role=option]')]
      .map(e => e.innerText.replace(/\s+/g, ' ').trim()).slice(0, 3);
  };
  for (const t of termos) console.log(t, '=>', (await gq(t)).join(' | '));
})();
```

---

### Etapa 7 — Faturamento (Econodata)

**Use os créditos só nos finalistas** que passaram pelas Etapas 3 a 6.

1. Entre na Econodata pelo **Chrome normal**. O login com Google não funciona em navegador embutido.
2. Abra `https://www.econodata.com.br/consulta-empresa/CNPJ_SEM_PONTUACAO`.
3. Clique em **Desbloquear**, ao lado de "Faturamento Estimado". Isso gasta **1 crédito**.
4. Lance o valor na coluna FATURAMENTO ESTIMADO.
5. Aplique a regra:
   - **De R$ 250 mil a R$ 700 mil/mês:** mantém.
   - **Muito abaixo:** marque "abaixo do perfil".
   - **Muito acima:** marque "acima do perfil, possível grande conta".

> **Atenção ao limite gratuito:** não use a busca por nome da Econodata para achar CNPJ. Ela trava a conta depois de umas 65 consultas e bloqueia também o desbloqueio. O CNPJ vem da base da Receita.

**Alternativa grátis** para sócios, Simples e capital de um CNPJ avulso:

```bash
curl -s https://brasilapi.com.br/api/cnpj/v1/CNPJ_SEM_PONTUACAO | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['razao_social'],'| socios',len(d.get('qsa') or []),'| simples',d.get('opcao_pelo_simples'),'| capital',d.get('capital_social'),'| porte',d.get('porte'))"
```

---

### Etapa 8 — Lançar na planilha

Uma linha por lead, com as colunas da seção 2. Modelo de **MOTIVO DA ESCOLHA**:

```
2 sócios; 35 anúncios ativos, criativo novo em 11/2026; livre na validação V4; Meta + Google
```

Ressalvas sempre em maiúsculas no começo:

```
ATENÇÃO: EX-CLIENTE V4. ...
CONFERIR cidade da página. ...
ATENÇÃO: pode ser rede (outras unidades com o mesmo nome). ...
```

Antes de entregar, **atualize os números da Meta e do Google**: contagens mudam de um dia para o outro (já vimos página cair de 30 para 5 anúncios).

---

## 6. Método alternativo (só para complementar)

Usado no começo e útil para achar marcas que a base da Receita não pega:

1. Na Biblioteca de Anúncios (Brasil, anúncios ativos), busque o **nome do segmento**: "implante dentário", "lentes de contato dental", "transplante capilar", "harmonização facial", "cirurgia plástica", "cirurgia refrativa", "clínica de emagrecimento", "nutrólogo" etc.
2. Escolha a dedo as clínicas e conte os anúncios de cada página (20 a 50).
3. Ache o CNPJ pela razão social no Google Ads (Etapa 6), pelo rodapé do site ou, em último caso, pela busca por nome da Econodata. Lembre do limite de ~65 consultas.
4. Siga para as Etapas 4 a 8.

Esse método rendeu menos: de 447 anunciantes saíram 71 na faixa e só 9 com CNPJ confirmado. O gargalo é sempre ligar a página ao CNPJ.

---

## 7. Checklist por lead

- [ ] Segmento dentro do ICP (e não é advocacia nem contabilidade)
- [ ] CNPJ ativo, matriz
- [ ] Até 2 sócios
- [ ] Porte "Demais" (ou faturamento confirmado na Econodata)
- [ ] 20 a 50 anúncios ativos na Meta (registrar se ficou fora da faixa)
- [ ] Cidade da página = cidade do CNPJ
- [ ] Validação V4 feita (cliente ativo sai; ex-cliente marcado)
- [ ] Google checado pela razão social
- [ ] Linha na planilha com motivo e link da página

---

## 8. Números de referência (rodada de nov/2026)

| Etapa | Quantidade |
|---|---|
| Estabelecimentos ativos nos CNAEs | 894.961 |
| Com porte "Demais" | 66.279 |
| Com até 2 sócios | 50.560 |
| Candidatos priorizados | ~12.300 |
| Checados na Meta (5 lotes) | ~800 |
| Leads confirmados e validados | 36 pelo funil invertido + 9 pelo método alternativo = **45** |
| Ex-clientes V4 entre eles | 7 |

Ritmo: **~5 a 10 leads por lote de 150 a 200 empresas**, cerca de 20 minutos de Meta por lote mais 10 minutos de conferência.
