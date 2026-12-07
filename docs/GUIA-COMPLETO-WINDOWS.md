> **Versão Windows:** este guia foi escrito para Mac. Os comandos de Windows (`.bat`, `whats.py`, Chrome de automação)
> e as regras atualizadas estão no `CLAUDE.md`, que **prevalece** onde houver diferença. `ouvinte.py` e `enviar_whats.sh` não existem nesta versão.

# Kit de replicação: SDR com discador automático + Claude Code

**Guia completo para cada SDR do time montar o próprio fluxo de ligações com o Claude Code como assistente.**

> **Em uma frase:** você entrega uma planilha de leads, o discador liga para um por vez pelo **seu** ramal API4COM,
> o card do lead aparece na tela, cada ligação é gravada e transcrita **no seu computador**, e o Claude preenche
> a **sua** planilha, agenda os retornos e prepara o follow-up. Você só conversa com o lead.

> **Importante:** este kit traz só a **estrutura** (scripts, regras, processo). Nada aqui aponta para a planilha,
> o ramal, o token, o e-mail ou o WhatsApp de outra pessoa. Tudo entre `<sinais assim>` é seu para preencher.

---

## Sumário

1. [O que o projeto faz](#1-o-que-o-projeto-faz)
2. [As 3 modalidades de lista](#2-as-3-modalidades-de-lista)
3. [Arquitetura](#3-arquitetura)
4. [Quem faz o quê](#4-quem-faz-o-quê)
5. [Pré-requisitos](#5-pré-requisitos)
6. [Estrutura de pastas](#6-estrutura-de-pastas)
7. [Instalação (1 vez)](#7-instalação-1-vez)
8. [Configurar com os SEUS dados](#8-configurar-com-os-seus-dados)
9. [Ensinar o Claude (memória)](#9-ensinar-o-claude-memória)
10. [Montar a fila a partir da planilha](#10-montar-a-fila-a-partir-da-planilha)
11. [Rotina do dia](#11-rotina-do-dia)
12. [Regras de ouro](#12-regras-de-ouro)
13. [Transcrição: humano × máquina](#13-transcrição-humano--máquina)
14. [Como preencher a planilha](#14-como-preencher-a-planilha)
15. [O card do lead](#15-o-card-do-lead)
16. [Retornos e Google Agenda](#16-retornos-e-google-agenda)
17. [Follow-up: WhatsApp e e-mail](#17-follow-up-whatsapp-e-e-mail)
18. [Outbound personalizado: enriquecimento e cases](#18-outbound-personalizado-enriquecimento-e-cases)
19. [Ouvinte de caixa postal (opcional)](#19-ouvinte-de-caixa-postal-opcional)
20. [Como conduzir a ligação (Chris Voss)](#20-como-conduzir-a-ligação-chris-voss)
21. [Detalhes técnicos da API4COM](#21-detalhes-técnicos-da-api4com)
22. [Erros que já aconteceram](#22-erros-que-já-aconteceram-e-não-podem-voltar)
23. [Problemas comuns](#23-problemas-comuns)
24. [Frases para pedir ao Claude](#24-frases-para-pedir-ao-claude)
25. [Relatório semanal](#25-relatório-semanal)
26. [Segurança e LGPD](#26-segurança-e-lgpd)
27. [Prompt de arranque (copiar e colar)](#27-prompt-de-arranque-copiar-e-colar)

---

## 1. O que o projeto faz

- Liga para **todos** os leads de uma lista, um por vez, pelo seu ramal: o webphone toca, você atende e a API liga para o lead.
- Mostra no navegador um **card** com quem está na linha agora: dados, histórico, motivo da perda e uma pergunta de abertura.
- **Sem tempo ocioso:** caiu uma ligação, a próxima sai em ~5 s. As 3 tentativas de cada lead são intercaladas com outros leads.
- **Grava e transcreve** localmente (Whisper). Separa caixa postal de conversa real.
- O **Claude Code** lê cada conversa e preenche status + observação na planilha, agenda retornos na sua Google Agenda
  e prepara WhatsApp/e-mail de follow-up.
- **Meta de cada ligação:** reativar → entender a dor → **marcar reunião**.

> Aprendizado: em bases antigas, cerca de **1/3 dos telefones** mudou ou não existe. É normal e não é problema do ramal.

---

## 2. As 3 modalidades de lista

Cada lista roda **na sua própria pasta**, com fila, resultados, bloqueios e gravações próprios. Nunca misture.

| Modalidade | Base | Card mostra | Particularidades |
|---|---|---|---|
| **A. Leads perdidos** | leads que perderam (nunca respondeu, sem budget, sem timing…) | motivo e notas da perda + abertura por motivo | filtrar antes quem recusou (seção 10.2) |
| **B. Reunião sem venda** | leads que fizeram reunião e não fecharam | trilha (proposta parada / perdido), data da reunião, faturamento, fase | base saturada de follow-up: ao 1º "não liga mais" → sem interesse + bloqueio |
| **C. Outbound personalizado** | lista fria montada por ICP/segmento (ex.: clínicas com anúncios ativos) | **todas** as colunas + dor do segmento, vulnerabilidades, links (Google, Maps, Instagram, site) | vários telefones por lead (decisor → celular → tel 2 → fixo), cases do mesmo segmento, envio de material |

O discador é o mesmo; muda o card e o que o Claude faz depois da ligação.

---

## 3. Arquitetura

```
Sua planilha (Google Sheets)
        │  Claude lê pelo conector
        ▼
fila_completa.csv ──► discador_api4com.py ──► API4COM  POST /calls  (toca no SEU webphone → liga para o lead)
                           │                                   │
                           ▼                                   ▼
                    card_atual.html                    gravação (record_url)
                    (quem está na linha)                       │
                           │                                   ▼
                    card.html no navegador          transcrever.py (faster-whisper local)
                    http://127.0.0.1:<porta>                   │
                                          caixa postal ◄───────┼───────► conversa (HUMANO)
                                          volta p/ fila        │         nao_ligar.txt + Claude lê
                                          (até 3/dia)          │         e preenche a planilha,
                                                               │         agenda retorno, follow-up
                                     ouvinte.py (opcional) ────┘
                                     derruba caixa postal ao vivo
```

Arquivos de controle que ligam tudo pela coluna `linha` (número real da linha na planilha):
`resultados.csv`, `discador_log.txt`, `nao_ligar.txt`, `retornos.csv`, `obs_card.json`, `PAUSA`.

---

## 4. Quem faz o quê

| Quem | Faz | Não faz |
|---|---|---|
| **SDR (você)** | atende o webphone, conversa, marca reunião, decide pausar/retomar, valida WhatsApp | discar, anotar, controlar tentativas |
| **Discador** | fila, retentativas, limite 3/dia, card, retornos agendados, pausa, sonda do ramal | derrubar ligação atendida (nunca usa `/hangup` em conversa) |
| **Transcrição** | baixa gravações, transcreve, separa máquina × humano, bloqueia quem conversou, refila caixa postal | — |
| **Ouvinte** (opcional) | ouve os primeiros 45 s e derruba caixa postal/operadora | derrubar se ouviu pessoa |
| **Claude Code** | monta a fila, configura scripts, lê transcrições, preenche planilha, agenda retornos, redige follow-up, confere card × número | ligar, mandar WhatsApp ou marcar reunião **sem a sua ordem** (exceto o que você autorizar de forma permanente) |

---

## 5. Pré-requisitos

| Item | Detalhe |
|---|---|
| Mac com Python 3 | `python3 --version` (o `ouvinte.py` e o envio de WhatsApp são só macOS) |
| Claude Code | com conectores **Google Sheets** e **Google Calendar** autorizados na **sua** conta (Gmail se for enviar e-mail) |
| **Sua** planilha | Google Sheets com, no mínimo: nome, empresa, telefone, status (lista suspensa), observações |
| **Seu** token API4COM | peça ao gestor; fica num arquivo `.env` local |
| **Seu** ramal | peça ao gestor ou ao Claude (`GET /extensions` filtrando pelo seu e-mail) |
| Webphone API4COM | aberto no Chrome, **online**, com headset, **nunca minimizado** |
| WhatsApp Desktop | só se for usar envio pelo Mac (modalidade C) |

Limite da API: **15 disparos por minuto por ramal**. O saldo da conta API4COM é compartilhado: avise o gestor antes de volumes grandes.

---

## 6. Estrutura de pastas

**O que vem no kit:** `discador_api4com.py`, `transcrever.py`, `ouvinte.py`, `enviar_whats.sh`, `v4_logo.png`,
`.env.exemplo`, `nao_ligar.txt`, `numero_errado.txt`, `retornos.csv`, `obs_card.json` (vazios),
`fila_exemplo.csv`, `fila_reuniao_exemplo.csv`, `fila_outbound_exemplo.csv`,
`enriquecimento.exemplo.json`, `cases_segmento.exemplo.json` e este guia.
Para cada lista nova, copie a pasta inteira do kit (uma pasta por lista).

```
~/Documents/<sua-pasta>/
├── discador_api4com.py      # discador (fila, card, limite, retornos, pausa)
├── transcrever.py           # download + transcrição + humano × máquina
├── ouvinte.py               # (opcional) derruba caixa postal ao vivo
├── v4_logo.png              # logo do card
├── .venv/                   # ambiente Python com faster-whisper
├── fila_completa.csv        # gerado pelo Claude a partir da planilha
├── card.html                # página fixa do card (gerada)
├── card_atual.html          # conteúdo atual do card (gerado; não abrir direto)
├── chamada_atual.json       # ligação em curso (gerado)
├── resultados.csv           # 1 linha por tentativa (gerado)
├── discador_log.txt         # log do discador (gerado)
├── sonda_log.txt            # cada POST /calls com http e tempo (gerado)
├── transcricao_log.txt      # log da transcrição (gerado)
├── nao_ligar.txt            # linhas bloqueadas, 1 por linha
├── retornos.csv             # linha,hora,feito
├── obs_card.json            # {"linha": "observação em destaque no card"}
├── PAUSA                    # se existir, nada é discado
├── gravacoes/               # .mp3 e .txt (DADO SENSÍVEL)
│
├── reuniao_sem_venda/       # modalidade B: mesma estrutura, pasta própria
└── outbound_<nome>/         # modalidade C: mesma estrutura +
    ├── enriquecimento.json  #   {"linha": {"instagram", "site", "vulns": [...]}}
    ├── cases_segmento.json  #   {"segmento": [["Nome do case", "link"], ...]}
    ├── numero_errado.txt    #   telefones errados ("6.1"), sem bloquear o lead
    └── enviar_whats.sh      #   envio pelo WhatsApp Desktop
```

**Copie de um colega só os scripts e o logo.** Nunca copie `resultados.csv`, `discador_log.txt`, `retornos.csv`,
`nao_ligar.txt`, `obs_card.json`, `fila_*.csv`, `enriquecimento.json`, `gravacoes/` nem `.env`. Eles nascem vazios no seu 1º dia.

---

## 7. Instalação (1 vez)

```bash
cp -R <onde-você-salvou>/kit-time ~/Documents/<sua-pasta> && cd ~/Documents/<sua-pasta>
cp .env.exemplo .env        # e preencha token + ramal

python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install faster-whisper            # transcrição 100% local
# só se for usar o ouvinte.py:
.venv/bin/pip install numpy pyobjc-framework-ScreenCaptureKit pyobjc-framework-CoreMedia
```

- Na 1ª transcrição o modelo `small` (~250 MB) baixa sozinho.
- **Sempre** rode o transcritor com `.venv/bin/python`. O `python3` do sistema não tem o faster-whisper e a transcrição para em silêncio.

Configuração: copie `.env.exemplo` para `.env` (na mesma pasta dos scripts) e preencha:
```
API4COM_TOKEN=<seu_token>
RAMAL=<seu_ramal>
```
Prefere guardar o `.env` em outro lugar? Rode com `API4COM_ENV=<caminho>`. `RAMAL=<ramal>` na linha de comando vence o `.env`.
Sem ramal, o discador se recusa a rodar.

---

## 8. Configurar com os SEUS dados

Os scripts deste kit já vêm **limpos**: não têm ramal, nome, token nem planilha de ninguém.
O ramal e o token vêm do seu `.env` (seção 7). O card escolhe o layout sozinho pelas colunas da fila:

| Fila tem a coluna… | Card |
|---|---|
| `anuncios_meta` | **outbound** completo (modalidade C) — ver `fila_outbound_exemplo.csv` |
| `trilha` | **reunião sem venda** (modalidade B) — ver `fila_reuniao_exemplo.csv` |
| nenhuma das duas | **leads perdidos** (modalidade A) — ver `fila_exemplo.csv` |

O que você ainda pode querer personalizar (peça ao Claude):

| Onde | Variável / trecho | Valor |
|---|---|---|
| `discador_api4com.py` | `escrever_card()` / colunas lidas da fila | se a sua planilha tiver colunas diferentes dos exemplos |
| `discador_api4com.py` | `card_outbound()`: dores e perguntas por segmento, `cases_do()` | se o seu outbound não for de clínicas de saúde/estética |
| `discador_api4com.py` | `PERGUNTAS` (aberturas por motivo) | seus motivos de perda / situações |
| `transcrever.py` | `APRESENTOU = re.compile(r"\bv ?4\b|v4 ?com|gerente|matriz")` | palavras que **você** só fala para pessoa |
| `ouvinte.py` | `APP = "chrome"` | navegador onde roda o webphone |
| porta do card | `8765` (lista A), `8766` (lista C)… | uma porta por pasta, se rodar mais de uma |
| `enviar_whats.sh` | assinatura nas mensagens | seu nome / "V4 Company" |

Domínio API4COM: `<sua-unidade>.api4com.com`. Base da API: `https://api.api4com.com/api/v1/`, header `Authorization: <token>`.

---

## 9. Ensinar o Claude (memória)

O Claude Code guarda memória por pasta. Diga a ele o que salvar, ou cole os modelos abaixo pedindo *"salva isso na sua memória"*.
Uma memória = um fato. Estrutura sugerida:

| Memória | Conteúdo |
|---|---|
| `projeto-<lista>.md` | o que é a lista, link da planilha, aba, colunas, opções de status, pasta, porta do card |
| `api4com-conexao.md` | onde está o token (caminho, **nunca** o valor), seu ramal, domínio |
| `regras-discador.md` | as regras de ouro (seção 12) + as que você for acrescentando, com o **porquê** |
| `respostas-curtas.md` | "estou ligando ao vivo: respostas curtas, 1 pergunta por vez, decidir pelo óbvio" |
| `progresso.md` | onde parou (linha), números da semana, leads quentes, pendências |
| `follow-up.md` | modelo de WhatsApp/e-mail aprovado, assinatura, o que é autorizado sem pedir |

**Modelo de memória de planilha:**
```
Planilha "<nome>": <link>, aba "<aba>". Colunas: <A nome>, <B empresa>, <C telefone> ...
Status (coluna <X>, lista suspensa): <NÃO ATENDEU / SEM INTERESSE / MQL / RETORNAR DEPOIS>.
Observações: coluna <Y>. Não mexer em nenhuma outra coluna.
Pasta: ~/Documents/<sua-pasta>/<lista>. Card: http://127.0.0.1:<porta>/card.html.
```

**Regra de ouro da memória:** sempre que você corrigir o Claude, peça *"lembra disso"*. Ele grava a regra e o motivo,
e não repete o erro na próxima sessão. No início de cada sessão: *"lê o progresso e me diz onde paramos"*.

---

## 10. Montar a fila a partir da planilha

### 10.1 Formato
> *"Puxa a aba `<aba>` e gera a fila_completa.csv das linhas `<X>` a `<Y>`."*

O CSV leva a coluna `linha` (número real da linha na planilha) + as colunas que o card usa. Exemplo de cabeçalho:
```
linha,nome,empresa,telefone,cargo,segmento,email,origem,motivo_perda,notas_perda,status,observacoes
```
Na modalidade C (vários telefones por lead), **1 linha por telefone**: `linha` = `"<linhaPlanilha>.<n>"`
(ex.: `6.1`, `6.2`), na ordem Decisor → Celular → Tel 2 → Fixo, com colunas `tel_tipo`, `tel_n`, `todos_tel`.
Atendeu em um número → o lead inteiro é bloqueado.

### 10.2 Filtro antes de ligar (modalidade A)
Ligue só para quem **não recusou**. Peça ao Claude para aplicar via `nao_ligar.txt` **antes** de soltar a fila:

- **Motivos aceitos:** Nunca respondeu, Deixou de responder, Sem budget, Sem timing, Sem necessidade, Sem autoridade.
- **Fora:** Sem interesse, Engano/Não lembra, Blocklist, SPAM, Pessoa física, Duplicado, Já é cliente etc.
- Mesmo nos aceitos, **corte** se a nota da perda indicar recusa ("não tem interesse", "não fez cadastro", "fechou com outra", "desliga quando ouve o nome", "vai vender a empresa"…).

### 10.3 Fila única
**Nunca rode fila pequena sozinha:** fila curta deixa o discador ocioso esperando o registro da API.
Junte tudo numa fila do dia: retornos/religar pendentes no topo → linhas novas → números "mortos" (1 tentativa) no fim.

### 10.4 Divisão no time
Se mais de um SDR usa a mesma base, **cada um pega uma faixa de linhas diferente**.

---

## 11. Rotina do dia

### 11.1 Ligar (nesta ordem)
```bash
cd ~/Documents/<sua-pasta>
touch PAUSA                                                  # começa pausado

# 1) card — SEMPRE antes de qualquer ligação
python3 -m http.server <porta> --bind 127.0.0.1 &
open http://127.0.0.1:<porta>/card.html

# 2) discador (retoma sozinho de onde parou)
RAMAL=<seu_ramal> nohup python3 -u discador_api4com.py fila_completa.csv --tentativas 3 --a-partir <linha> >> discador_log.txt 2>&1 &

# 3) transcrição contínua (outro terminal)
while true; do .venv/bin/python transcrever.py 15; sleep 40; done

# 4) (opcional) ouvinte
.venv/bin/python ouvinte.py            # --observar só anota, sem derrubar

# 5) conferiu que o card abriu? então libera
rm PAUSA
```
`--a-partir` = primeira linha da planilha a discar. `--tentativas 1` para números "mortos".

### 11.2 Pausar e retomar
```bash
touch PAUSA     # nenhuma ligação nova; a atual NÃO é derrubada
rm PAUSA        # retoma
```
**Nunca mate o processo para pausar.** Diga ao Claude "pausa" / "ativa".
Reiniciar o discador é seguro: ele relê `resultados.csv` + `discador_log.txt` e não repete ligação.

### 11.3 Durante o dia (o Claude faz sozinho)
- A cada `HUMANO Lxx` da transcrição: lê a conversa, preenche status + observação, atualiza `obs_card.json`, agenda retorno.
- Quem fechou 3 tentativas sem contato: `NÃO ATENDEU` + `3 tentativas sem contato em DD/MM`.

### 11.4 Fim do dia
1. `touch PAUSA` e espere a última ligação cair.
2. *"Fecha o dia: transcreve o que falta, preenche a planilha, confere retornos na agenda e atualiza o progresso."*
3. Confira MQLs e "a fazer" (convites, confirmações, WhatsApp).
4. Pare discador, transcrição, ouvinte e servidor (Ctrl+C / `kill`).

---

## 12. Regras de ouro

1. **Nunca ligar sem o card aberto na tela.** Primeiro abre o card, confirma, depois remove o `PAUSA`.
2. **Ligar para todos os leads da fila** (depois do filtro da seção 10.2). Quem decide se o número presta é a ligação.
3. **Máximo 3 ligações por número por dia**, contadas no registro da API4COM antes de cada disparo.
4. **Nunca religar para quem já conversou** (`nao_ligar.txt`), inclusive retornos agendados.
5. **Exceção:** retorno **pedido pelo lead** vence o bloqueio: tire a linha do `nao_ligar.txt` e coloque em `retornos.csv`.
6. **Pediu para sair da base ou deu negativa:** sem interesse + `nao_ligar.txt` **na hora**.
7. **Sem tempo ocioso:** caiu, já sai a próxima (sonda a cada ~5 s).
8. **O card mostra quem está na linha, nunca o próximo.**
9. **Nunca derrubar uma ligação atendida.** Quem desliga é o SDR.
10. **Caixa postal ou filtro de chamadas:** desligue na hora (ou deixe o ouvinte fazer).
11. **Situação delicada** (hospital, doença, luto): não religar no dia; o SDR decide.
12. **Número errado** ("não é ele/ela") na modalidade C: só **aquele** telefone sai (`numero_errado.txt`); o lead segue nos outros.
13. **Nada de WhatsApp, e-mail ou reunião sem a sua ordem**, exceto o que você autorizar de forma permanente (e o Claude anotar na memória).
14. **Tudo na planilha**, no mesmo dia, com data e horário.
15. **Duas listas no mesmo ramal: nunca ao mesmo tempo.** Um discador por ramal.

---

## 13. Transcrição: humano × máquina

`transcrever.py 15` baixa toda gravação com ≥ 15 s, transcreve e classifica:

| Saída | Significado | Ação |
|---|---|---|
| `HUMANO Lxx` | conversa real | linha vai para `nao_ligar.txt`; Claude preenche a planilha |
| `MAQUINA_REFILA Lxx` | caixa postal / operadora | lead volta para a fila |
| `MAQUINA_FIM Lxx` | caixa postal e já fez as 3 | `NÃO ATENDEU` |

Como decide:
- **Máquina:** frases como "não está disponível", "após o sinal", "deixe sua mensagem", "caixa postal", "fora da área",
  "tente mais tarde", "permaneça na linha". Qualquer uma = máquina.
- **Humano:** se aparece uma palavra que **o SDR só fala para pessoa** (ex.: "gerente", "matriz", "V4"), é conversa,
  mesmo que o filtro de chamadas tenha tocado antes.
- **Seu nome sozinho NÃO conta:** você fala o nome para o filtro de chamadas do celular.

`duration ≥ 15 s` não garante pessoa: caixa postal e filtro também completam. Na dúvida, o Claude lê a transcrição inteira.
Para conferir horário de retorno ditado na ligação, peça para reouvir com o modelo `medium` (mais preciso).

---

## 14. Como preencher a planilha

Adapte às suas colunas e opções de status.

### Status

| Status | Quando |
|---|---|
| `NÃO ATENDEU` | não atendeu, caixa postal, número errado/inexistente, falou com terceiro sem retorno |
| `SEM INTERESSE` / `No ICP` | disse que não quer, não é ICP, pediu para sair da base |
| `RETORNAR DEPOIS` | pediu retorno com data/hora (vai para a agenda) |
| `MQL` | fez sentido **e** há reunião marcada |
| *(vazio)* | conversa em andamento (ex.: seguiu para o WhatsApp) |

### Observações

| Situação | Texto |
|---|---|
| Sem contato | `3 tentativas sem contato em DD/MM.` (+ "número mudou", "inexistente", "rejeitada") |
| Caixa postal (ainda na fila) | `DD/MM HHhMM: caixa postal. Religando.` |
| Retorno | `DD/MM HHhMM: atendeu <quem>. Lead não estava. RETORNAR DD/MM ÀS HHhMM.` |
| Sem interesse | `DD/MM HHhMM: falou com <nome>. Sem interesse: <motivo curto>.` |
| MQL | ver modelo abaixo |

**Modelo de MQL:**
```
DD/MM HHhMM (N min): falou com <nome>. REUNIÃO <DIA> DD/MM ÀS HHhMM. Decisor: <quem>.
Dor: <o que quer resolver>. Hoje: <investimento, fornecedor, resultado>. Histórico: <no-shows etc.>.
A FAZER: convite com link; confirmação na véspera e na manhã.
```

### Destaque no card (`obs_card.json`)
Quando a observação é **importante** (pediu retorno, terceiro atendeu, combinado, nome certo a pedir, "JÁ CONVERSOU: …"),
o Claude grava também `{"<linha>": "<texto>"}` em `obs_card.json`: aparece em amarelo no card na próxima ligação.
"Caixa postal" e "3 tentativas sem contato" **não** entram.

---

## 15. O card do lead

- `card.html` é fixo: busca `card_atual.html` a cada 0,7 s e só troca quando muda (não pisca).
- Abra **sempre** `http://127.0.0.1:<porta>/card.html`, nunca o `card_atual.html` direto.
- `v4_logo.png` na mesma pasta. Visual: topo vermelho V4 (`#E30613`), faixa de status, nome em destaque, grade de dados, abertura num quadro branco.
- Escrita **atômica** (`card_atual.tmp` → renomeia) para não aparecer em branco.

| Campo | Vem de |
|---|---|
| Linha · Tentativa N/3 | linha da planilha + contagem real de ligações do dia |
| Nome, empresa, cargo, segmento, CNPJ, e-mail | colunas da sua planilha |
| Origem, temperatura, SDR anterior | colunas da planilha (se existirem) |
| Motivo e notas da perda | colunas da planilha |
| Observação importante (amarelo) | `obs_card.json` |
| Abertura (Chris Voss) | `PERGUNTAS` por motivo/situação |
| Rodapé | próximo da fila (só informativo) |

**Card completo (modalidade C)** acrescenta: todos os telefones, abertura com a dor do segmento + gancho Google,
perguntas de qualificação por segmento, links (Google, Maps, Instagram, site), caixa vermelha **"Vulnerabilidades"**
vinda do `enriquecimento.json`, e os cases do segmento.

| Status no card | Significado |
|---|---|
| `LIGANDO — atenda o <ramal>` | disparando para este lead |
| `EM LIGAÇÃO desde HH:MM:SS` | ligação deste lead em andamento |
| `PAUSADO` | arquivo `PAUSA` existe; mostra o último lead |

O card **não sabe** se o lead atendeu ou caiu na caixa postal (a API só registra ~1 min depois). Isso vem da transcrição.

---

## 16. Retornos e Google Agenda

- **No discador:** acrescente `<linha>,<HH:MM>,` em `retornos.csv` (hora vazia = agora). Na hora, o lead entra no topo da fila.
- **Na agenda:** **todo** retorno combinado vira evento na **sua** Google Agenda, criado pelo Claude:
  - título `Retorno: <Nome> (<Empresa>), L<linha>`, 15 min, lembrete 10 min;
  - telefone + resumo da conversa na descrição; **não convidar o lead**;
  - "daqui 1h30", "semana que vem", "ano que vem" também entram (escolher dia útil e horário comercial, um a cada 15 min).
- O Claude varre as transcrições `HUMANO` do dia atrás de retorno combinado. Horário que passou sem ligação → remarca e avisa.
- **Confira o dia da semana com `date`** antes de escrever "segunda/terça" em qualquer mensagem.

---

## 17. Follow-up: WhatsApp e e-mail

### Regras gerais
- Só com a sua ordem, ou com **autorização permanente** que você der por escrito (ex.: *"transcreva todas as ligações e envie o e-mail de material sem pedir minha permissão"*). O Claude anota isso na memória.
- WhatsApp em **lotes pequenos** (~15 por vez, até ~30–35/dia), texto levemente variado.
- 1–2 perguntas por mensagem, tom humano. Foco é a **reunião**, não mandar material "para agradar".
- Lead que quer resolver tudo no WhatsApp e foge da reunião: 1 tentativa firme; recusou → sem interesse.
- MQL: convite com link + confirmação na véspera e na manhã.

### WhatsApp pelo Mac (`enviar_whats.sh`)
```bash
./enviar_whats.sh 55DDDNUMERO "mensagem"
```
Abre `whatsapp://send`, aperta Enter e confere lendo a tela (`ENVIADO_OK` / `CONFERIR`).
Precisa: WhatsApp Desktop logado e **Acessibilidade** liberada para o Terminal (Ajustes > Privacidade e Segurança).
Não ler conversas pessoais além do necessário.

### Modelo: pediu material
- **WhatsApp** (humano): retoma a ligação → dor citada na ligação → 2 cases do mesmo segmento com link → "mandei também no e-mail" → pergunta aberta.
- **E-mail** (mais formal), assunto: `<Empresa> + Material V4 Company`:
  1. o que você viu sobre a empresa (dados reais / vulnerabilidades);
  2. as 4 frentes personalizadas: Aquisição, Engajamento, Monetização, Retenção (cada uma uma vez);
  3. 3 cases do mesmo segmento com link;
  4. "sem pacote pronto": convite para 30 min + pergunta de dia/horário.
  - Assinatura: `<Seu nome> / V4 Company`.
- **Falou com secretária/recepção:** o e-mail é **para o decisor**: *"Olá, <Dr(a). Nome>, conversei hoje com <nome>, da sua recepção, que me passou este e-mail para falar diretamente com você sobre a <Empresa>."* Nunca escrever como se tivesse falado com o decisor.
- E-mail ditado confuso na gravação → conferir com as colunas de e-mail da planilha; só perguntar se não bater.

### Modelo: retorno combinado com o decisor
Duas mensagens separadas, só para o decisor (não para secretária):
1. `Olá <Nome>, tudo bem?` + quebra de linha + `<Seu nome> - V4 Company`
2. `<Dia da semana> eu retorno às <HH>h00, conforme combinado. Abs`

Salvar o contato no app Contatos como `<Nome> - <Empresa>`.

---

## 18. Outbound personalizado: enriquecimento e cases

Para a modalidade C, antes de ligar o Claude monta:

- **`enriquecimento.json`** por linha: Instagram, site e lista de **vulnerabilidades** (ex.: "não anuncia no Google",
  "Instagram grande, mas não aparece no Google", "muitos anúncios ativos: perguntar custo por avaliação, não por lead").
  Achou Instagram/site novo na ligação → atualizar o JSON.
- **`cases_segmento.json`**: cases da **planilha de cases da sua unidade**, agrupados por segmento.
  O material enviado usa **sempre** case do mesmo segmento do lead. Não cite empresas que fecharam ou cases desatualizados.
- Ex-clientes na lista: marque e use abordagem de reativação.

---

## 19. Ouvinte de caixa postal (opcional)

`ouvinte.py` escuta ao vivo **só o áudio que sai do Chrome** (a voz do lead, não o seu microfone) e derruba a ligação
pela API ao ouvir caixa postal ou mensagem da operadora.

Segurança embutida:
- filtro de chamadas do celular **não** derruba (a pessoa pode atender depois);
- ouviu fala de pessoa ("alô", "oi", "pois não") antes de frase de máquina → **nunca** derruba;
- só age nos primeiros 45 s; cada ligação é decidida uma vez.

Precisa da permissão **"Gravação de Tela e Áudio"** para o Terminal. Comece com `--observar` (só anota "DESLIGARIA") por um dia.

Sem ouvinte, existe uma lacuna de 2–3 min quando o webphone fica preso depois de uma caixa postal: desligue na hora.

---

## 20. Como conduzir a ligação (Chris Voss)

- Perguntas calibradas com **"Como" / "O que" / "Qual"**. Nunca "Por quê".
- **Rótulo** antes de perguntar (*"Parece que…"*), **espelhamento** das últimas palavras.
- Perguntas que pedem "não": *"Seria um problema…?"*, *"Você seria contra…?"*.
- Sem pitch longo. Se o lead responder só "sim", descubra o motivo.

| Motivo da perda | Abertura |
|---|---|
| Sem interesse | "[Nome], parece que da última vez não era o momento. O que mudou por aí desde então?" |
| Nunca respondeu | "[Nome], você deixou seu contato com a V4 um tempo atrás. O que estava buscando resolver no marketing naquela época?" |
| Deixou de responder | "[Nome], parece que a conversa com a V4 ficou parada no meio do caminho. Seria um problema retomarmos em 2 minutos?" |
| Sem budget | "[Nome], me parece que o orçamento foi o que travou da última vez. Como está esse cenário hoje?" |
| Sem necessidade | "[Nome], parece que vocês já resolveram o marketing por outro caminho. Como está o resultado disso hoje?" |
| Reunião sem venda | "[Nome], a gente conversou em <mês> e a proposta ficou parada. O que pesou na decisão naquela época?" |
| Outros | "[Nome], você conversou com a V4 um tempo atrás. O que te fez buscar a gente naquela época?" |

Qualificação que funciona: *"Quanto vocês investem hoje em marketing?"*, *"O faturamento aumentou, diminuiu ou manteve?"*,
*"Mais alguém participa da decisão ou só você?"*, *"Que hora é melhor para eu te retornar?"*.

Objeções mais comuns: valor/fee fixo e falta de continuidade de um atendimento anterior. "Me chama no WhatsApp" é frequente → mandar na hora.

---

## 21. Detalhes técnicos da API4COM

| Fato | Consequência |
|---|---|
| `POST /calls` `{extension, caller, called, metadata}` responde em ~1 s | a resposta não diz quando a ligação acaba |
| Ramal ocupado → **424** na hora, sem tocar | o discador entende "linha ocupada" e tenta a cada ~5 s |
| `GET /calls` mostra a ligação **40–60 s depois** que ela cai | não dá para esperar o registro para discar a próxima |
| `id` do `POST` ≠ `id` do registro | vínculo por número + horário |
| `/dialer` descontinuado | usar `/calls` |
| `422` = número inválido · `404` = ramal ou token errado | pula o lead · para o discador |
| `/hangup` dá 404 em linha já encerrada | webphone preso: desligar no webphone |
| Gravação em `record_url` (exige header `Authorization`) | baixada pelo `transcrever.py` |
| Sem webhook nem endpoint de chamada ativa | tudo por sondagem |
| Horários em Brasília mesmo com sufixo "Z" | comparar como hora local; não converter fuso |

`hangup_cause`: `NORMAL_CLEARING` (completou), `ORIGINATOR_CANCEL` (não atendeu), `NUMBER_CHANGED`, `UNALLOCATED_NUMBER` (inexistente), `CALL_REJECTED`, `NORMAL_TEMPORARY_FAILURE`.

`sonda_log.txt` registra cada `POST /calls` (http e tempo): use para medir ociosidade **antes** de mexer no código.

---

## 22. Erros que já aconteceram (e não podem voltar)

| Erro | Correção |
|---|---|
| Ligação saiu sem card e o SDR ficou perdido | card aberto e confirmado antes de remover o `PAUSA` |
| Card mostrava o **próximo** lead e o SDR chamou a pessoa errada | card só troca quando a nova ligação sai (HTTP 200) |
| Discador parado 1 min esperando o registro | sonda a cada ~5 s + tentativas intercaladas |
| Reinício religou para quem tinha acabado de marcar reunião | retomada lê o log das ligações disparadas |
| 4 ligações para o mesmo número | trava de 3/dia contada na API |
| Card em branco ("sumiu") | gravação atômica |
| Caixa postal contada como conversa | detector de frases de máquina |
| Lead que pediu para sair foi religado (transcrição achou que era caixa postal) | palavras que o SDR só fala para pessoa = humano |
| Ligou para quem já tinha recusado na base | filtro de motivo/nota da perda **antes** de ligar |
| Transcrição parou 2 dias | rodar sempre com `.venv/bin/python` |
| Fila pequena deixou o discador ocioso | fila única do dia |
| Mensagem com dia da semana errado | conferir com `date` |
| Retorno combinado ficou fora da agenda | **todo** retorno vai para a agenda, inclusive os vagos |

---

## 23. Problemas comuns

| Sintoma | O que fazer |
|---|---|
| Nada liga, card em "Aguardando…" | webphone offline ou ramal ocupado; após 15 min o log mostra `ALERTA` |
| `PARANDO: http=404` | ramal (`RAMAL=`) ou token errado |
| Card em branco ou parado | servidor local caiu: suba de novo e reabra o `card.html` |
| Lacuna de 2–3 min entre ligações | webphone preso após caixa postal: desligue na hora ou use o ouvinte |
| Lead conversou mas voltou para a fila | acrescente a linha em `nao_ligar.txt` |
| Lead bloqueado mas era caixa postal | tire de `nao_ligar.txt` e acrescente `linha,,` em `retornos.csv` |
| Retorno não saiu | a linha está em `nao_ligar.txt` |
| Transcrição não anda | rodou com `python3` do sistema; use `.venv/bin/python` |
| Muitos `NUMBER_CHANGED` | normal em base antiga |

---

## 24. Frases para pedir ao Claude

| Frase | O que acontece |
|---|---|
| *"Configura o discador com o meu ramal e a minha planilha"* | ajusta os scripts (seção 8) |
| *"Monta a fila das linhas X a Y"* | gera `fila_completa.csv` + aplica o filtro |
| *"Pode iniciar"* | abre o card, confere, sobe discador + transcrição, remove `PAUSA` |
| *"Pausa"* / *"Ativa"* | cria / apaga `PAUSA` |
| *"Está preenchendo a planilha?"* | transcreve o que falta e preenche |
| *"O número está batendo com o card?"* | confere card × número discado × planilha |
| *"<Nome> MQL"* / *"<Nome> sem interesse"* | status rápido |
| *"Retorna a linha 44 às 18h"* | `retornos.csv` + evento na agenda |
| *"Manda o material para a linha 12"* | WhatsApp + e-mail no modelo aprovado |
| *"Fecha o dia"* | resumo, pendências, progresso atualizado |
| *"Lembra disso"* | grava a regra na memória |

---

## 25. Relatório semanal

Peça toda sexta: *"Gera o relatório da semana no mesmo formato da anterior."* Estrutura:
- ligações feitas, leads trabalhados, atendidas ≥ 15 s, conversas reais;
- MQLs / reuniões marcadas, retornos pendentes, leads quentes e próximos passos;
- % de números inválidos;
- aprendizados (objeções, aberturas que funcionaram, ajustes no discador);
- onde parou (linha) para a próxima sessão.

---

## 26. Segurança e LGPD

- **Token** só no seu `.env`. Nunca em chat, planilha, e-mail, print, memória do Claude ou commit.
- **Gravações e transcrições** têm dados pessoais: ficam **só no seu computador** (transcrição local). Não compartilhe `gravacoes/`; apague o que não for mais necessário.
- Ao passar o kit para alguém: **só scripts + logo + este guia**. Nunca dados, filas, logs ou gravações.
- Não repita CPF ou dados pessoais em mensagens. Respeite quem pediu para não ser contatado.

---

## 27. Prompt de arranque (copiar e colar)

Abra o Claude Code na pasta que você recebeu e cole, preenchendo os `<…>`:

```
Você vai ser meu assistente SDR na V4 Company com discador automático (API4COM), card do lead na tela,
transcrição local e preenchimento automático da planilha. Eu só converso com o lead. O resto é com você.

Leia antes de tudo o KIT-REPLICACAO-TIME.md desta pasta.

MEUS DADOS (pergunte numa mensagem só o que faltar):
- Nome: <NOME> | E-mail V4: <EMAIL>
- Ramal API4COM: <RAMAL> (se eu não souber, descubra com GET /extensions filtrando pelo meu e-mail)
- Token e ramal: no .env desta pasta (API4COM_TOKEN= e RAMAL=). Leia de lá e nunca escreva o token em lugar nenhum.
- Planilha: <LINK>, aba <ABA>, linhas <X> a <Y>
- Modalidade: <A leads perdidos | B reunião sem venda | C outbound personalizado>
- Status: coluna <LETRA>, opções <...>. Observações: coluna <LETRA>. Não mexa em outras colunas.

MONTAGEM (sem me perguntar):
1. Use esta pasta do kit (uma pasta por lista). Os scripts já vêm limpos; confira que o .env tem o meu token e ramal.
2. Se a minha planilha tiver colunas diferentes dos exemplos, ajuste a fila/card (seção 8 do kit).
3. Crie o .venv e instale o faster-whisper.
4. Gere a fila_completa.csv da minha planilha, aplique o filtro da seção 10.2 e ajuste o card às minhas colunas.
5. Teste card, token e ramal. Avise em 1 linha que está pronto.
6. Salve na memória: minha planilha, colunas, ramal, caminho do token (não o valor) e as regras de ouro.

QUANDO EU DISSER "PODE INICIAR": abra o card e confirme, suba discador + transcrição contínua,
remova o PAUSA, e a cada conversa preencha a planilha e agende retornos na minha agenda sem eu pedir.

COMO FALAR COMIGO: estou ligando ao vivo. Respostas curtas, no máximo 1 pergunta por vez, decida pelo óbvio.
```
