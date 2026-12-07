# MANUAL MESTRE — SDR V4 + Claude Code

> **O que é:** o registro completo, ação por ação, de como um SDR da V4 trabalha com o Claude Code como assistente.
> Tem cada projeto, cada ferramenta, cada frase (no telefone e no chat) e a reação que ela dispara, cada modelo de mensagem
> e cada regra, com o erro real que deu origem a ela.
>
> **Para quem:** cada SDR do time que vai montar o **próprio** sistema. Nada aqui usa dados de outra pessoa:
> planilha, ramal, token, WhatsApp, e-mail e agenda são **seus**. Tudo entre `{chaves}` ou `<sinais>` é seu para preencher.
>
> **Como ler:** a 1ª vez, leia inteiro (cerca de 40 min). Depois, use como consulta: o sumário leva direto a cada parte.
> O `CLAUDE.md` deste repositório é a versão que o Claude segue. **Se este manual e o `CLAUDE.md` divergirem, vale o `CLAUDE.md`.**
>
> Versão: 07/12/2026.

---

## Sumário

**Parte A — Entender**
1. [A ideia em 1 minuto](#1-a-ideia-em-1-minuto)
2. [Os projetos (frentes de trabalho)](#2-os-projetos-frentes-de-trabalho)
3. [As habilidades do Claude (o que ele sabe fazer)](#3-as-habilidades-do-claude-o-que-ele-sabe-fazer)
4. [Níveis de autonomia: o que ele faz sozinho e o que precisa da sua ordem](#4-níveis-de-autonomia)

**Parte B — Montar o seu**
5. [Dia 0: instalação passo a passo](#5-dia-0-instalação-passo-a-passo)
6. [Ensinar o Claude: as memórias que você precisa criar](#6-ensinar-o-claude-as-memórias)
7. [Montar a primeira lista](#7-montar-a-primeira-lista)

**Parte C — Operar**
8. [O dia, minuto a minuto](#8-o-dia-minuto-a-minuto)
9. [CATÁLOGO: o que você fala → o que acontece](#9-catálogo-o-que-você-fala--o-que-acontece)
10. [CATÁLOGO: o que o sistema detecta → o que o Claude faz](#10-catálogo-o-que-o-sistema-detecta--o-que-o-claude-faz)
11. [Workflows completos](#11-workflows-completos)
12. [Todos os modelos de mensagem](#12-todos-os-modelos-de-mensagem)
13. [Planilha: status e observações](#13-planilha-status-e-observações)
14. [O card do lead](#14-o-card-do-lead)
15. [Como conduzir a ligação](#15-como-conduzir-a-ligação)

**Parte D — Não errar**
16. [Regras de ouro (e o erro que gerou cada uma)](#16-regras-de-ouro-e-o-erro-que-gerou-cada-uma)
17. [Como falar com o Claude](#17-como-falar-com-o-claude)
18. [Problemas comuns e solução](#18-problemas-comuns-e-solução)
19. [Gestão: metas, gargalo e relatório diário](#19-gestão-metas-gargalo-e-relatório-diário)
20. [Segurança e LGPD](#20-segurança-e-lgpd)
21. [Prompt de arranque (copiar e colar)](#21-prompt-de-arranque)
22. [Checklist diário (imprimir)](#22-checklist-diário)

---

# PARTE A — ENTENDER

## 1. A ideia em 1 minuto

**Você só fala ao telefone. Todo o resto é do Claude.**

```
 Planilha / Enriquece ──► Claude monta a fila ──► Discador (API4COM, seu ramal) ──► toca no SEU webphone
                                                         │                                 │
                                                  card do lead na tela              você atende e o lead é chamado
                                                  (quem está NA LINHA)                         │
                                                                                         gravação
                                                                                               │
                                                                     transcrição local (Whisper) no seu computador
                                                                                               │
                                     ┌──────────────── caixa postal ◄──────────┴──────────► conversa (HUMANO)
                                     │                 volta p/ fila (máx. 3/dia)                   │
                                     ▼                                                               ▼
                                 próxima ligação em ~5 s                 Claude lê a conversa INTEIRA e, sem você pedir:
                                                                         planilha · agenda · WhatsApp · e-mail ·
                                                                         Enriquece · mktlab · card · aviso de 1 linha
```

- **Meta de cada ligação:** reativar → entender a dor → **marcar reunião com dia e hora**.
- **Meta do Claude:** que você passe o máximo de tempo **na linha** e zero tempo preenchendo, agendando ou digitando mensagem.
- Em base antiga, cerca de **1/3 dos telefones** mudou ou não existe. É normal.

---

## 2. Os projetos (frentes de trabalho)

Cada frente roda **na sua própria pasta** (`listas/<nome>/`), com fila, resultados, bloqueios e gravações próprios.
**Nunca misture duas frentes numa pasta, e nunca rode dois discadores no mesmo ramal ao mesmo tempo.**

| # | Frente | Base | O que muda no card | O que muda no pós-ligação |
|---|---|---|---|---|
| A | **Leads perdidos** | leads que perderam (Blackbox, Leadbroker…) | motivo + notas da perda, abertura por motivo | filtro de quem recusou **antes** de ligar (seção 7.2) |
| B | **Reunião sem venda** | fizeram reunião e não fecharam (trilha proposta parada / perdido) | data da reunião, faturamento, fase, trilha | base saturada: no 1º "não liga mais" → sem interesse + bloqueio |
| C | **Outbound personalizado** (ex.: clínicas) | lista fria montada por ICP | **todas** as colunas + dor do segmento, vulnerabilidades, cases, links | material com case do MESMO segmento, vários telefones por lead, Enriquece sempre |
| D | **NaPinça.IA** (garimpo) | Receita + Biblioteca de Anúncios Meta/Google + Econodata | — | entrega **só a lista**; nada além sem ordem. Playbook: `napinca-ia/PLAYBOOK_NaPinca_IA.md` |
| E | **Arsenal IA / Material** | base de cases por segmento | — | lead pediu material → `arsenal-ia/INDICE.md` |
| F | **Retornos e quentes** | quem pediu retorno ou conversou e parou | contexto da última conversa em amarelo | fila do dia com retornos vencidos **no topo** |

### Sistemas que conversam entre si

| Sistema | Papel | Quem mexe |
|---|---|---|
| **Planilha Google** (por frente) | status + observação de cada linha | Claude (só nas colunas de status e de observação) |
| **API4COM** | discagem, registro e gravação | discador (`sistema/discador_api4com.py`) |
| **Enriquece AI** | CRM de prospecção: leads qualificados, BANT/DISC/Tier, retornos (Cockpit), reunião | Claude preenche; **BANT é seu** |
| **mktlab** | CRM V4: lead que marcou reunião (responsável, data/hora, closer, SQL) | Claude, pelo Claude in Chrome |
| **Google Agenda** | retornos (15 min) e reuniões (link do Meet) | Claude |
| **WhatsApp Web** | retorno, material, confirmação de reunião, respostas | Claude, pelo `sistema/whats.py` |
| **Gmail** | e-mail de material e relatório diário | Claude |
| **Google Drive** | painel diário | rotina das 19h |
| **Sales Hub** | metas e resultado do mês | você consulta; o Claude usa no relatório |

**Regra de sincronia:** todo evento importante vai para **todas** as fontes na mesma rodada (planilha + Enriquece + agenda + discador/card).
Ninguém pode precisar abrir a gravação para saber o que aconteceu.

---

## 3. As habilidades do Claude (o que ele sabe fazer)

| Habilidade | Ferramenta | Usada para |
|---|---|---|
| Ler e escrever na planilha | conector **Google Sheets** | montar fila; preencher status/obs |
| Criar e mudar eventos | conector **Google Calendar** | retornos, conferir reunião, pegar link do Meet |
| Enviar e buscar e-mail | conector **Gmail** (`includeSignature: true`) | material, relatório; buscar e-mails que já funcionaram (`in:sent "+ V4 Company"`) |
| Salvar arquivo no Drive | conector **Google Drive** | painel diário |
| Discar, ouvir, transcrever | `discador_api4com.py`, `transcrever.py` (faster-whisper local) | o ciclo das ligações |
| Histórico de ligações por lead | `sistema/historico.py` | antes de religar ou mandar mensagem |
| Histórico no card | `sistema/historico_card.py` (a cada 60 s) | você ver as tentativas anteriores na tela |
| WhatsApp | `sistema/whats.py ler / enviar` | ler a conversa **antes** e enviar conferindo o número |
| Enriquece por API | `sistema/enriquece.py obs / timing / retorno / nota_ligacao / vincular / ver / eu` | observações, retornos no Cockpit, vincular ligações |
| Telas web (Enriquece, mktlab, Sales Hub) | **Claude in Chrome** (cliques por `ref`) | agendar reunião no Enriquece, cadastrar no mktlab |
| Monitorar ao vivo | **Monitor** (`tail -F` do `transcricao_log.txt`) | processar cada ligação na hora, sem você cobrar |
| Agendar tarefas | **/schedule** (rotina na nuvem) e launchd/Agendador | relatório das 7h30, painel das 19h |
| Validar links | `curl` + navegador | todo link de case antes de enviar |
| Pesquisar empresa | Biblioteca de Anúncios Meta, Google Ads Transparency, BrasilAPI, Econodata | enriquecimento, vulnerabilidades, faturamento |
| Cadências do Enriquece | skills `enriquece-cadencias` / `enriquece-ai-playbook` | fila de atividades, com **aprovação em lote** antes de enviar |
| Memória | arquivos de memória do Claude Code | guardar cada regra e o porquê dela (seção 6) |

---

## 4. Níveis de autonomia

Combine isso com o Claude **por escrito** no 1º dia e peça para ele salvar na memória. É o que tira você da burocracia.

| Nível | Ações |
|---|---|
| **Automático, sem avisar** | caixa postal, refila, discagem, atualizar card/histórico, registrar "não atendeu" |
| **Automático + aviso de 1 linha** | preencher planilha; retorno na agenda + `retornos.csv` + WhatsApp de retorno; e-mail e WhatsApp de material; workflow completo de reunião marcada (Enriquece, mktlab, contato, confirmação); bloquear quem recusou; número errado; responder lead que escreveu no WhatsApp, no seu tom |
| **Só com a sua ordem explícita** | mudar status/fase no Enriquece, inscrever em cadência, marcar ganho/perdido, apagar dados, mexer em colunas da planilha que não são as dele, desbloquear quem talvez tenha conversado, mandar mensagem em massa, cadastrar no Enriquece lead de base fria que não marcou nem fez sentido |
| **Do SDR, nunca do Claude** | o BANT (B, A, N, T) no Enriquece, a conversa, a decisão de pausar, a escolha do closer quando há dúvida |

> Frase que libera o nível 2 (adapte e diga ao Claude): *"Pode fazer 100% por você: planilha, agenda, WhatsApp, e-mail e Enriquece,
> sem me pedir. Eu só fico na linha. Me avisa em uma linha o que fez."*

---

# PARTE B — MONTAR O SEU

## 5. Dia 0: instalação passo a passo

Tempo: ~20–30 min. Faça com o Claude aberto na raiz do repositório.

### 5.1 O que pedir antes
| Item | Com quem |
|---|---|
| Token da API4COM + **seu** ramal | gestor (ou `GET /extensions` filtrando pelo seu e-mail) |
| Chave `ENRIQUECE_ANON` (mesma para o time) | gestor, por canal seguro |
| Acesso ao Enriquece AI, mktlab, Sales Hub | gestor |
| Link da **sua** planilha de leads | você |
| Python 3.11+, Google Chrome, Claude Code | instalar |

### 5.2 Passos
| # | Mac | Windows | Teste que prova que deu certo |
|---|---|---|---|
| 1 | `git clone` do repositório (ou unzip) | idem, numa pasta **sem espaço e fora do OneDrive** (ex.: `C:\SDR-V4`) | a pasta tem `CLAUDE.md` |
| 2 | `mac/instalar.sh` | `windows\INSTALAR.bat` | cria `.venv` e baixa o modelo do Whisper |
| 3 | copiar `.env.example` → `.env` e preencher `API4COM_TOKEN`, `RAMAL`, `ENRIQUECE_ANON`, `SDR_NOME`, `SDR_ASSINATURA` | idem | `<python> sistema/historico.py atualizar` baixa as suas ligações |
| 4 | `mac/abrir_chrome_sdr.sh` → login no WhatsApp Web (QR) e no Enriquece | `windows\ABRIR_CHROME_SDR.bat` | `<python> sistema/whats.py ler <seu número>` e `<python> sistema/enriquece.py eu` |
| 5 | claude.ai › Configurações › Conectores: **Sheets, Calendar, Gmail, Drive** | idem | o Claude lê sua planilha |
| 6 | extensão **Claude in Chrome** instalada e logada | idem | o Claude abre o mktlab numa aba |
| 7 | webphone API4COM aberto no Chrome, **online**, com headset, **nunca minimizado** | idem | uma ligação de teste toca |

`<python>` = Mac `.venv/bin/python` · Windows `.venv\Scripts\python.exe`. **Nunca** o `python3` do sistema: ele não tem o Whisper e a transcrição para em silêncio.

**Mac, permissões** (Ajustes › Privacidade e Segurança): **Acessibilidade** para o Terminal (WhatsApp pelo app) e **Gravação de Tela e Áudio** (só se for usar o `ouvinte.py`).

Depois, no Claude: **"leia o CLAUDE.md e configure o sistema comigo"**. Ele faz o resto um passo por vez.

### 5.3 Estrutura que você vai ter
```
CLAUDE.md                regras que o Claude segue
MANUAL-MESTRE.md         este arquivo
.env                     SEU token e ramal (nunca compartilhar)
sistema/                 discador, transcrição, card, whats, enriquece, histórico, painel
mac/ ou windows/         iniciar, pausar, retomar, parar, instalar, Chrome do SDR, rotina das 19h
listas/<lista>/          uma pasta por frente:
   fila_completa.csv       a fila (coluna "linha" = nº da linha na planilha)
   resultados.csv          1 linha por tentativa
   gravacoes/              mp3 + txt (DADO SENSÍVEL)
   transcricao_log.txt     HUMANO / MAQUINA_REFILA / MAQUINA_FIM
   nao_ligar.txt           linhas bloqueadas
   numero_errado.txt       telefones errados ("12.1"), sem bloquear o lead
   pulados_por_regra.txt   o que saiu por regra (para poder reverter)
   retornos.csv            linha,hora,feito (COM cabeçalho)
   obs_card.json           {"linha": "texto em amarelo no card"}
   enriquece_ids.json      {"linha": "id do lead no Enriquece"}
   enriquecimento.json     instagram, site, vulnerabilidades (outbound)
   PAUSA                   se existir, nada é discado
dados/                   estado, msg.txt, painel, enriquece_pendente.txt
```

---

## 6. Ensinar o Claude: as memórias

O Claude Code guarda memória por pasta. **Uma memória = um fato + o porquê + como aplicar.** Sempre que corrigir o Claude,
diga *"lembra disso"*. Abaixo, as memórias que o SDR que montou este sistema tem. Crie as suas com os **seus** dados.

| Memória | Conteúdo (modelo) |
|---|---|
| `projeto-<frente>` | "Planilha {link}, aba {aba}. Colunas: {nome}, {empresa}, {telefone}… Status na coluna {X}: {opções}. Observações na coluna {Y}. Não mexer em outras colunas. Pasta `listas/{lista}`. Card na porta {8765}." |
| `api4com` | "Token em `.env` (nunca escrever o valor). Ramal {N}. Domínio {unidade}.api4com.com." |
| `regras-discador` | as regras da seção 16, cada uma com o porquê |
| `respostas-curtas` | "Estou ligando ao vivo: respostas curtas, no máx. 1 pergunta por vez, decidir pelo óbvio." |
| `agilidade` | "Padrão conhecido = executar direto e avisar em 1 linha. Evento rotineiro (caixa postal, refila) = não responder nada. Não reinvestigar código nem memória." |
| `autonomia` | o que você liberou (seção 4), com a data |
| `processar-na-hora` | "Ao tirar o PAUSA, armar o Monitor das transcrições e processar cada ligação sem eu pedir. Rearmar a cada 30 min." |
| `contexto-antes-de-ligar` | "Antes de soltar qualquer fila: ler WhatsApp + planilha de cada lead e escrever no obs_card a última conversa." |
| `sincronizar-tudo` | a tabela da seção 11.6 |
| `workflow-reuniao` | seção 11.3, com os seus closers |
| `confirmacao-whats` | os 2 modelos de confirmação com a sua assinatura |
| `material` | modelo de e-mail/WhatsApp, "conversei com sua equipe", validar links, `includeSignature` |
| `numero-que-funcionou` | "Lead com número comprovado: só esse número; os outros vão para numero_errado + pulados_por_regra." |
| `enriquece` | como acessa, IDs dos campos, o que é proibido sem ordem, quem entra lá (só qualificado) |
| `mktlab` | formulário e ordem (seção 11.4) |
| `historico` | "`historico.py <nome/tel/Lxx>` antes de religar ou mandar mensagem." |
| `metas` | metas do mês (Sales Hub) e o gargalo |
| `progresso` | onde parou (linha), números da semana, leads quentes, pendências |
| `relatorio-diario` | como a rotina funciona e onde mexer |

**Início de toda sessão:** *"lê o progresso e me diz onde paramos"*. **Fim:** *"fecha o dia e atualiza o progresso"*.

---

## 7. Montar a primeira lista

### 7.1 Formato
Peça: *"Puxa a aba {aba} da minha planilha e gera `listas/{lista}/fila_completa.csv` das linhas X a Y."*
- A coluna `linha` é o **número real da linha na planilha**: é ela que liga fila, card, bloqueios e planilha.
- Exemplos de cabeçalho: `listas/exemplo/` e `sistema/fila_*_exemplo.csv`. O card escolhe o layout pela coluna:
  tem `anuncios_meta` → outbound completo; tem `trilha` → reunião sem venda; nenhuma → leads perdidos.
- **Vários telefones por lead** (outbound): 1 linha por telefone, `linha` = `"12.1"`, `"12.2"`…, na ordem
  **Decisor → Celular → Tel 2 → Fixo**. O discador faz a **cascata**: o 2º número só é discado quando o 1º esgotou as tentativas do dia sem atender.

### 7.2 Filtro ANTES de ligar (obrigatório)
- **Motivos de perda que podem ser ligados:** Nunca respondeu, Deixou de responder, Sem budget, Sem timing, Sem necessidade, Sem autoridade.
- **Fora:** Sem interesse, Engano/Não lembra, Blocklist, SPAM, Pessoa física, Duplicado, **Já é cliente V4 (nunca ligar)**.
- **Mesmo nos aceitos, corte** se a nota da perda indicar recusa: "não tem interesse", "não fez cadastro", "fechou com outra",
  "ouve V4 e desliga", "vai vender a empresa".
- Quem já conversou com você (consulte o `historico.py`) → `nao_ligar.txt`, **exceto** retorno pedido pelo lead.
- Lead com número comprovado → só esse número.

### 7.3 Fila única do dia
**Nunca rode uma fila pequena sozinha** (o discador fica ocioso esperando o registro da API). Ordem:
1. retornos vencidos e retornos do dia;
2. religar pendentes;
3. linhas novas;
4. números "mortos" no fim (1 tentativa).

### 7.4 Contexto ANTES de soltar (obrigatório)
Para **cada** lead que já teve contato: o Claude lê a última conversa do WhatsApp (`whats.py ler`), a observação da planilha e o
histórico, e escreve no `obs_card.json`: **quem é o contato, o que foi dito por último (com data), o que está pendente e a frase de abertura**.
Quem pediu outro dia ou recusou sai da fila **antes** de discar.

### 7.5 Divisão no time
Mesma base para mais de um SDR → **cada um pega uma faixa de linhas diferente**. Ex-cliente ou lead de outro SDR: não ligar.

---

# PARTE C — OPERAR

## 8. O dia, minuto a minuto

| Hora | Quem | O quê |
|---|---|---|
| **07h30** | rotina na nuvem | e-mail "Relatório SDR — {dia} DD/MM": ritmo vs. meta, onde travou, 3–5 ações do dia (seção 19) |
| 08h00 | você | lê o relatório (2 min); abre webphone, Chrome do SDR (WhatsApp + Enriquece), Claude Code |
| 08h05 | você → Claude | *"lê o progresso e monta a fila de hoje"* |
| 08h05–08h20 | Claude | filtro (7.2), fila única (7.3), **contexto de cada lead no card** (7.4), retornos do dia no topo; avisa "fila pronta: N leads, X retornos" |
| 08h20 | você → Claude | *"bora ligar"* |
| 08h20 | Claude | **1º abre o card** e confirma que está na tela → sobe discador, transcrição e histórico → **só então** tira o `PAUSA` → arma o **Monitor** |
| durante | você | atende, conversa, marca. Caixa postal/filtro → desliga na hora |
| durante | Claude | a cada transcrição: seções 9 e 10, **na mesma rodada**, aviso de 1 linha. Rearma o Monitor a cada 30 min |
| almoço | você → Claude | *"pausa"* → `PAUSA` (a ligação em curso **não** cai) |
| volta | você → Claude | *"ativa"* → reabre o card, confirma, tira o `PAUSA` |
| fim | você → Claude | *"pausa e fecha o dia"* |
| fim | Claude | transcreve o que falta; planilha 100% preenchida (inclusive sem conversa); retornos na agenda; `enriquece.py vincular`; atualiza memória de progresso; lista o "a fazer" de amanhã |
| **19h00** | rotina no computador | vincula ligações no Enriquece, `historico.py atualizar`, `painel_diario.py`, sobe o painel no Drive (base do relatório das 7h30) |
| D-1 e 1 h antes de cada reunião | Claude | confirmação no WhatsApp (ver 12.6) |

---

## 9. CATÁLOGO: o que você fala → o que acontece

### 9.1 No TELEFONE (sua voz, captada pela gravação)

O Claude não ouve ao vivo: ele lê a **transcrição** logo depois que a ligação cai. Por isso o que você fala vira instrução.
Fale de forma clara nos pontos-chave (nome, dia, hora, e-mail, closer).

| Você fala na ligação | Como o sistema interpreta | Reação automática |
|---|---|---|
| "…da **V4** Company", "da **matriz**", "sou **gerente**…" | prova de que havia **pessoa** na linha (você só fala isso para gente) → `HUMANO` | linha vai para `nao_ligar.txt`; Claude lê e processa |
| Só o seu nome (para o filtro de chamadas do celular) | **não** conta como pessoa | segue como máquina/filtro |
| "Posso te ligar **{dia} às {HH}h**?" + lead aceita | retorno combinado | workflow **Retorno** (11.1) |
| Secretária: "ele não está, liga depois das 14h" | retorno **sem decisor** | agenda + `retornos.csv` + nome da secretária no card; **sem** WhatsApp (só se manda para o decisor) |
| "Te mando um material no WhatsApp e no e-mail. Qual seu e-mail?" | pediu material + e-mail ditado | workflow **Material** (11.2); e-mail ditado conferido com o modelo `medium` e com a planilha |
| "Vou marcar com o **Pedro Neves** / **Vinicius Mercante**, {dia} às {HH}h" | reunião marcada + closer identificado | workflow **Reunião marcada** (11.3) inteiro, sozinho |
| Lead dita outro telefone / "me liga no celular" | número novo confirmado | vira o **único** número do lead; os outros saem (com registro em `pulados_por_regra.txt`) |
| Lead: "me chama no WhatsApp" | canal preferido | mensagem na hora, retomando a ligação |
| Lead: "não tenho interesse", "me tira da lista", "não liga mais" | recusa | status sem interesse/No ICP + `nao_ligar.txt` **na hora** |
| "Não é ele", "número errado", "não conheço essa empresa" | número errado | **só esse número** vai para `numero_errado.txt`; o lead segue nos outros |
| Lead em hospital, luto, doença | situação delicada | não religar no dia; anotar; você decide |
| Caixa postal / "deixe sua mensagem" | máquina | desligue na hora → `MAQUINA_REFILA` → volta para a fila (até 3/dia) |
| Ligação muda / só o filtro de chamadas | não é conversa | volta para a fila |
| Lead fala dores, números, time, mídia | contexto para o closer | vai para a observação, Oportunidades/Gaps no Enriquece e o card |

### 9.2 No CHAT com o Claude (texto ou voz ditada)

| Você diz | O Claude faz |
|---|---|
| "lê o progresso e me diz onde paramos" | lê memória + `resultados.csv` + agenda; responde em 3–5 linhas |
| "monta a fila de hoje" / "monta a fila das linhas X a Y" | 7.1 a 7.4 completo; avisa em 1 linha |
| "**bora ligar**" / "ativa" / "solta" / "pode iniciar" | **1º abre o card e confirma**, depois sobe tudo, tira o `PAUSA`, arma o Monitor |
| "**pausa**" | cria `PAUSA` (não mata processo, não derruba a ligação) |
| "para tudo" | `parar_tudo`; confirma o que ficou pendente |
| "o número está batendo com o card?" | confere card × número discado × planilha |
| "{Nome} MQL" / "{Nome} sem interesse" | status rápido na planilha + bloqueios |
| "retorna a linha 44 às 18h" | `retornos.csv` + evento na agenda + tira do `nao_ligar` |
| "manda o material para a linha 12" | workflow Material |
| "marquei com a linha 23, quinta 10h, Pedro" | workflow Reunião marcada |
| "o que esse lead já falou?" / "histórico do L8" | `historico.py L8` + WhatsApp + planilha, resumido |
| "está preenchendo a planilha?" | transcreve o que falta e preenche **tudo**, inclusive "não atendeu" |
| "fecha o dia" | seção 8 (fim) |
| "relatório da semana" | ligações, conversas, reuniões, retornos, números inválidos, aprendizados, onde parou |
| "**lembra disso**" | grava a regra na memória, com o porquê |
| "toca a fila do Enriquece" | skill de cadências: triagem → rascunhos → **você aprova em lote** → envia |

---

## 10. CATÁLOGO: o que o sistema detecta → o que o Claude faz

| Evento | Onde aparece | Reação |
|---|---|---|
| `HUMANO Lxx` | `transcricao_log.txt` | lê a transcrição **inteira** → classifica (retorno / material / reunião / recusa / errado / sem decisão) → executa o workflow → planilha → card → 1 linha de aviso |
| `MAQUINA_REFILA Lxx` | idem | nada (silêncio); o lead volta sozinho |
| `MAQUINA_FIM Lxx` / 3 tentativas sem contato | idem / `resultados.csv` | planilha: `NÃO ATENDEU` + "3 tentativas sem contato em DD/MM" |
| Ligação sem conversa (filtro, número mudou) | `resultados.csv` | **também vai para a planilha**: NÃO ATENDEU + data, número e resultado |
| `NUMBER_CHANGED` / `UNALLOCATED_NUMBER` | `hangup_cause` | anota "número mudou/não existe"; segue para o próximo número do lead |
| Ligação ≥60 s só com filtro na gravação | transcrição | fica bloqueada por segurança; **pergunta se você falou com a pessoa** antes de desbloquear |
| Transcritor marcou HUMANO por engano | leitura do Claude | tira do `nao_ligar` (se for engano de número, só aquele número em `numero_errado`) |
| Card mostra um lead e quem atende é outro | você avisa | **pausa** e investiga antes de seguir |
| `Traceback` / `Error` | log | corrige na hora (ex.: pasta nova sem `fila_completa.csv`; transcritor rodando sem o `.venv`) |
| HTTP **424** em sequência | `sonda_log.txt` | ramal ocupado/webphone preso: peça para desligar no webphone; após 15 min, `ALERTA` |
| HTTP **404** | log | ramal ou token errado → o discador para |
| Retorno com horário vencido sem ligação | agenda × `resultados.csv` | remarca, avisa e põe no topo da próxima fila |
| Lead respondeu no WhatsApp | leitura do WhatsApp | trata como ligação: lê, responde no seu tom, registra (planilha + Enriquece + agenda se houver horário) |
| `SEM_TOKEN` no Enriquece | `enriquece.py` | pede para abrir o Enriquece no Chrome do SDR e reenvia o que está em `dados/enriquece_pendente.txt` |
| "Closer ocupado neste horário" | tela do Enriquece | pergunta a você ou escolhe outro horário já combinado com o lead |
| "Lead já existe com este CNPJ" | mktlab | ex-cliente/lead de outro: pede outro CNPJ do grupo ou a transferência |
| Link de case com 403/000 no `curl` | validação | abre no navegador; quebrado → sai do e-mail e do `cases_segmento.json` |
| WhatsApp `FALHOU` / `CONFERIR` | `whats.py` | **lê a conversa antes de reenviar** (para não duplicar) |
| Login do `claude` da rotina perto de vencer | rotina das 19h | avisa para rodar `claude setup-token` e salvar o token no arquivo da rotina |

---

## 11. Workflows completos

### 11.1 Retorno combinado
1. Reouvir o trecho do horário com o modelo `medium`, se houver dúvida.
2. **Conferir o dia da semana com `date`** (já mandaram "terça" quando era segunda).
3. **Google Agenda:** título `Retorno: {Nome} ({Empresa}), L{linha}`, **15 min**, lembrete **10 min**, telefone + resumo na descrição, **sem convidar o lead**.
4. `retornos.csv`: `linha,HH:MM,` e tirar a linha do `nao_ligar.txt` (**retorno pedido vence o bloqueio**).
5. `obs_card.json`: o contexto ("Pediu retorno 14h. Falar com Dra. X. Dor: …").
6. Planilha: `RETORNAR DEPOIS` + `DD/MM HHhMM: … RETORNAR DD/MM ÀS HHhMM.`
7. Enriquece (se o lead estiver lá): `enriquece.py timing` + `enriquece.py retorno <linha> AAAA-MM-DDTHH:MM "nota"` (aparece no Cockpit).
8. **Se quem atendeu foi o decisor:** os 2 WhatsApps de retorno (12.1) e salvar o contato `{Nome} - {Empresa}`.
9. Retornos vagos ("daqui 1h30", "semana que vem", "ano que vem") **também** entram na agenda: dia útil, horário comercial, um a cada 15 min.

### 11.2 Pediu material
1. Segmento do lead → `arsenal-ia/INDICE.md` (planilha matriz de cases, abas OUTLIERS e GERAL; priorize YouTube e BI) e `cases_segmento.json`.
   **Case do MESMO segmento.** Nunca citar empresa que fechou (marcada na planilha de cases).
2. **Validar CADA link:** `curl -sL -o /dev/null -w "%{http_code}"`; 403/000 → abrir no navegador; quebrado → fora.
   Central interna de cases (atrás de login) **nunca** vai para o lead: só os links públicos de cada case.
3. **WhatsApp** (humano): retoma a ligação → dor citada → 2–3 cases com link → "mandei também no e-mail" → pergunta aberta.
4. **E-mail** (mais formal), assunto **`{Empresa} + Material V4 Company`**: o que você viu (dados reais/vulnerabilidades) → 4 frentes V4
   personalizadas (Aquisição, Engajamento, Monetização, Retenção, cada uma **uma vez**) → 3 cases do segmento → sem pacote pronto,
   convite para 30 min → pergunta de dia/horário. Fecha com "Att," e **`includeSignature: true`** (não digitar o nome).
5. Falou com secretária/recepção → e-mail **para o decisor** (12.3). **Não cite nome de quem atendeu tirado da transcrição**
   (o Whisper já inventou nome): escreva "conversei hoje com a sua equipe", a menos que você confirme o nome.
6. E-mail ditado confuso → comparar com os e-mails da planilha; só perguntar se não bater com nada.
7. Planilha + Enriquece + aviso de 1 linha.

### 11.3 Marcou reunião (sozinho, assim que a ligação cai, nesta ordem)
1. **Ler a transcrição:** quem marcou, quem participa, dia/hora (`date`), **closer** (o que você falou: "marco para o Pedro Neves…"), e-mails ditados, dores e números.
2. **Enriquece: completar tudo, MENOS o BANT.** Site, Instagram (se faltar: Biblioteca de Anúncios Meta → links da página), Perfil DISC,
   Tier (Não ICP/Tiny/Small/Medium/Large/Enterprise), Faturamento (em reais, ex.: `256000`), Oportunidades, Gaps, Observação Decisor,
   telefones, Biblioteca Meta/Google. **Não sobrescrever o que você já preencheu.** Lead não existe → cadastrar.
3. **E-mail ditado** entra no cadastro **antes** de agendar.
4. **Por último no Enriquece: agendar a reunião** (Claude in Chrome, aba "Agendar reunião" do card):
   | Campo | Valor |
   |---|---|
   | Título | já vem ("V4 Company + {EMPRESA}") |
   | Descrição | padrão |
   | Responsável | o closer citado |
   | Faturamento estimado | **obrigatório**, reais sem centavos (`180000`); conferir na tela |
   | Duração | **sempre 1h30** |
   | Data/hora | 08:00–18:00, de 15 em 15 min |
   | E-mails dos participantes | já vem (lead, closer, você). **Definir a lista inteira de uma vez** (digitar insere no meio) |
   | Gerar link do Meet | marcado |
   - **Nunca clicar em "Usar nesta aba" do webphone** (toma o ramal do discador).
   - Depois de agendar abre "Enviar invite via WhatsApp": **fechar (X)**. A mensagem é a sua (12.5).
   - O evento cai na sua agenda com o link do Meet: pegar de lá.
5. **mktlab** (11.4).
6. **Contato** salvo como `{Nome do lead} - {Empresa}` (sincroniza com o WhatsApp).
7. **2 WhatsApps de confirmação** (12.5). Sem link do Meet → não manda a 2ª e avisa.
8. Planilha: `MQL` + observação no modelo da seção 13. Aviso de 1 linha.
9. Confirmação na véspera e 1 h antes (12.6).

### 11.4 mktlab (cadastro de quem marcou reunião)
1. Board OUTBOUND → **Adicionar**: Nome, Celular, Canal de aquisição **Prospecção Fria**, **depois** Canal de origem **Lista de Leads Frios**
   (trocar a aquisição zera a origem), Empresa, Temperatura **Morno**, Nacionalidade **Brasileira**, CNPJ (obrigatório).
2. **Alterar responsável** → você (o sistema atribui sozinho a outra pessoa).
3. **Informações da Reunião:** data/hora (`dd/mm/aaaa HH:mm`) e **Closer** (obrigatório para SQL). Não mexer em mais nada.
4. Mover **fase por fase**: Entrada → Tentativa de conexão → Conexão estabelecida → **Reunião agendada (SQL)**. Pular fase dá erro.
5. Só o cadastro: Spiced e outros campos, só se você pedir.
6. **Sempre cliques por `ref`** (find/read_page). Clique por coordenada já caiu em outro lead.

### 11.5 Lead que respondeu no WhatsApp
1. `whats.py ler` + `historico.py` + planilha.
2. Responder no seu tom (curto, humano, 1–2 perguntas), puxando para **dia e hora**.
3. Marcou → workflow 11.3. Pediu outro dia → 11.1. Recusou → bloqueio.

### 11.6 Sincronia: cada evento em todas as fontes
| Evento | Planilha | Enriquece | Agenda | Discador/card |
|---|---|---|---|---|
| Qualquer ligação | — | `vincular` (fim do dia) | — | — |
| Conversa / info relevante | status + obs com data/hora | `obs` + `nota_ligacao` | — | `obs_card.json` |
| Retorno combinado | RETORNAR DEPOIS + horário | `timing` + `retorno` (Cockpit) | evento 15 min | `retornos.csv` (fora do `nao_ligar`) |
| Número errado | obs | `obs` | — | `numero_errado.txt` |
| Info nova (Instagram, site, e-mail) | obs | campos do lead | — | `enriquecimento.json` |
| Reunião marcada | MQL + obs | completo + reunião | evento do Enriquece | bloqueio |

**Quem entra no Enriquece:** outbound personalizado = **todos**. Leads perdidos / reunião sem venda = **só se marcar reunião** ou a conversa
fizer sentido (dor clara, decisor, timing quente). Não cadastrar: não atendeu, sem interesse, número morto, No ICP.

---

## 12. Todos os modelos de mensagem

> Troque `{Seu Nome}` pela sua assinatura. Linhas em branco são obrigatórias. **Sempre `date` antes de escrever dia da semana.**
> **Sempre ler a conversa antes de enviar** (o `whats.py` recusa enviar sem leitura nos últimos 15 min).

### 12.1 Retorno combinado com o decisor (2 mensagens separadas)
```
Olá {Nome}, tudo bem?

{Seu Nome} - V4 Company
```
```
{Hoje|Segunda-feira|...} eu retorno às {HH}h00, conforme combinado. Abs
```

### 12.2 Não atendeu o retorno combinado
```
{Nome}, te liguei às {HH}h como combinamos, mas não consegui falar com você. Qual o melhor horário pra gente conversar? São 10 minutinhos.
```

### 12.3 E-mail de material — falou com a recepção (vai para o decisor)
```
Assunto: {Empresa} + Material V4 Company

Olá, {Dr(a). Nome},

Conversei hoje com a sua equipe, que me passou este e-mail para eu falar diretamente com {o senhor|a senhora} sobre a {Empresa}.

{O que eu vi: 2–3 dados reais — anúncios ativos, presença no Google, Instagram, site}

{4 frentes personalizadas: Aquisição · Engajamento · Monetização · Retenção — uma frase cada}

Alguns resultados de {segmento}:
• {Case 1} — {link}
• {Case 2} — {link}
• {Case 3} — {link}

Não trabalhamos com pacote pronto. A ideia é uma conversa de 30 minutos para entender o seu cenário.
Qual dia e horário ficam melhores para você?

Att,
```
(assinatura automática do Gmail)

### 12.4 WhatsApp de material (3 balões, um `whats.py enviar` com 3 argumentos)
```
Olá, {Nome}, tudo bem? Aqui é o {Seu Nome}, da V4 Company 👋
Conforme conversamos agora há pouco, separei um material pra você.
```
```
Você comentou sobre {dor}. Um resultado parecido que fizemos com {segmento}:
{link do case}
Mandei mais detalhes no seu e-mail.
```
```
O que mais faz sentido pra realidade da {Empresa} hoje? Consegue 30 min esta semana?
```
Até 3 balões de 2 a 3 linhas, UMA dor, UM link (o WhatsApp mostra a prévia), sem lista com tracinho. Os outros cases e a análise vão no e-mail.

### 12.5 Confirmação de reunião (2 mensagens, depois de salvar o contato `{Lead} - {Empresa}`)
```
Olá, {Nome}

{Seu Nome} - V4 Company
```
```
Conforme alinhamos, nossa reunião está confirmada!

📅 Data: {Dia da semana}, {dd/mm}
⏰ Horário: {HH:MM}
🔗 Link da reunião: {link do Google Meet}

Nesse encontro, nosso especialista {closer} vai aprofundar os pontos que conversamos, entender melhor o cenário atual da {Empresa} e avaliar oportunidades de crescimento e melhoria.

Contamos com sua presença!

Até lá!
```

### 12.6 Lembrete D-1 e 1 h antes (sugestão)
```
{Nome}, passando para lembrar da nossa conversa {amanhã|hoje} às {HH:MM} com o {closer}. Link: {Meet}. Te espero!
```

### 12.7 Objeção "já temos agência/equipe"
> "Faz todo sentido vocês já contarem com uma equipe, e é exatamente por isso que entramos em contato. A ideia não é substituir quem já
> atua com vocês, e sim **potencializar** o que já funciona. Seria absurdo pedir 20 minutos para mostrar onde enxergamos espaço de crescimento?"

### 12.8 Recusa clara
> "Entendido, obrigado pela sinceridade. Se o cenário mudar, fico à disposição." (e não insiste)

**Regras de WhatsApp:** lotes pequenos (~15 por vez, até ~30–35/dia), texto levemente variado, 1–2 perguntas, foco na **reunião**
(não em mandar material para agradar), sem preço nem pacote pelo WhatsApp. Lead que quer resolver tudo por lá e foge da reunião:
uma tentativa firme; recusou → sem interesse.

---

## 13. Planilha: status e observações

| Status | Quando |
|---|---|
| `NÃO ATENDEU` | não atendeu, caixa postal, número errado/inexistente, terceiro sem retorno |
| `SEM INTERESSE` / `No ICP` | não quer, não é ICP, pediu para sair |
| `RETORNAR DEPOIS` | pediu retorno com data/hora |
| `MQL` | fez sentido **e** tem reunião marcada |
| *(vazio)* | conversa em andamento (ex.: seguiu no WhatsApp) |

| Situação | Observação |
|---|---|
| Sem contato | `3 tentativas sem contato em DD/MM.` (+ "número mudou" / "inexistente" / "rejeitada") |
| Caixa postal (ainda na fila) | `DD/MM HHhMM: caixa postal. Religando.` |
| Retorno | `DD/MM HHhMM: atendeu {quem}. {Lead} não estava. RETORNAR DD/MM ÀS HHhMM.` |
| Sem interesse | `DD/MM HHhMM: falou com {nome}. Sem interesse: {motivo curto}.` |
| MQL | `DD/MM HHhMM (N min): falou com {nome}. REUNIÃO {DIA} DD/MM ÀS HHhMM com {closer}. Decisor: {quem}. Dor: {…}. Hoje: {investimento, fornecedor, resultado}. Histórico: {no-shows…}.` |

O Claude só escreve nas colunas de **status** e **observação**. Nunca em outra coluna sem você pedir.

---

## 14. O card do lead

- Sempre `http://localhost:8765/card.html` (uma porta por lista se rodar mais de uma). **Nunca** o `card_atual.html` direto.
- Mostra **quem está na linha agora**, nunca o próximo. Troca só quando a nova ligação sai.
- Escrita atômica: não fica em branco. Atualiza a cada 0,7 s sem piscar.

**Layout (versão atual):**
- **Topo:** número em ligação formatado, status (`LIGANDO — atenda o {ramal}` / `EM LIGAÇÃO desde HH:MM:SS` / `PAUSADO`), linha e tentativa N/3.
- **Faixa de números-chave:** anúncios Meta, Google, faturamento, decisor.
- **Esquerda:** vulnerabilidades (caixa vermelha), cases do segmento, contato e links (Google, Maps, Instagram, site).
- **Direita:** **histórico automático** (nº de ligações, atendidas, ligações de hoje, 3 últimas tentativas, todos os números),
  **avisos em amarelo** (`obs_card.json`: "JÁ CONVERSOU: …", retorno, nome certo a pedir), abertura e perguntas de qualificação.

O card **não sabe** se o lead atendeu ou caiu na caixa postal (a API registra ~1 min depois): isso vem da transcrição.
Só observação **importante** vai para o amarelo ("caixa postal" e "3 tentativas" não entram).

---

## 15. Como conduzir a ligação

**Técnica Chris Voss:** perguntas calibradas com "Como / O que / Qual" (nunca "Por quê"), **rótulo** antes de perguntar ("Parece que…"),
**espelhamento** das últimas palavras, perguntas que pedem "não" ("Seria um problema…?", "Seria absurdo…?"). Sem pitch longo.

| Situação | Abertura |
|---|---|
| Nunca respondeu | "{Nome}, você deixou seu contato com a V4 um tempo atrás. O que estava buscando resolver no marketing naquela época?" |
| Deixou de responder | "{Nome}, parece que a conversa com a V4 ficou parada no meio do caminho. Seria um problema retomarmos em 2 minutos?" |
| Sem budget | "{Nome}, me parece que o orçamento foi o que travou da última vez. Como está esse cenário hoje?" |
| Sem necessidade | "{Nome}, parece que vocês já resolveram o marketing por outro caminho. Como está o resultado disso hoje?" |
| Reunião sem venda | "{Nome}, a gente conversou em {mês} e a proposta ficou parada. O que pesou na decisão naquela época?" |
| Outbound (clínica) | dor do segmento + gancho Google ("vi que vocês anunciam bastante na Meta, mas não aparecem quando procuro {serviço} em {cidade}…") |

**Qualificação que funciona:** "Quanto vocês investem hoje em marketing?" · "O faturamento aumentou, diminuiu ou manteve?" ·
"Mais alguém participa da decisão?" · "Que hora é melhor para eu te retornar?" · Outbound: "Quanto custa uma avaliação, não um lead?"

**Objeções mais comuns:** valor/fee fixo e falta de continuidade de atendimento anterior. "Me chama no WhatsApp" é frequente → manda na hora.

**Feche SEMPRE com dia e hora.** Ao marcar, diga em voz alta o closer e o horário ("vou marcar com o {closer}, {dia} às {HH}h"):
é isso que o Claude usa para agendar.

---

# PARTE D — NÃO ERRAR

## 16. Regras de ouro (e o erro que gerou cada uma)

| # | Regra | Erro real que gerou |
|---|---|---|
| 1 | **Nunca ligar sem o card aberto.** Passo 1 de qualquer "bora ligar": abrir o card e confirmar; só depois tirar o `PAUSA`. Vale para toda lista e toda pasta. | ligação saiu sem card; o SDR ficou perdido (aconteceu mais de uma vez, com bronca em maiúsculas) |
| 2 | **Contexto antes de ligar:** reler WhatsApp/planilha de cada lead e pôr a última conversa no card. | discou para quem tinha pedido "segunda" e para quem já tinha dito "sem interesse, clínica à venda" |
| 3 | **Processar cada ligação na hora** (Monitor armado logo após tirar o `PAUSA`). | retorno pedido não foi para a agenda; o SDR teve que cobrar |
| 4 | **Ligação sem conversa também vai para a planilha.** | 9 linhas ficaram sem status no fim do dia |
| 5 | **Máximo 3 ligações por número por dia** (contadas na API). | 4 ligações para o mesmo número |
| 6 | **Nunca religar quem conversou** (`nao_ligar.txt`). | lead que pediu para sair foi religado (transcrição achou que era caixa postal) |
| 7 | **Palavras que você só fala para gente ("V4", "matriz", "gerente") = humano. Seu nome sozinho não conta.** | idem |
| 8 | **Retorno pedido pelo lead vence o `nao_ligar`.** | lead que pediu retorno ficou bloqueado |
| 9 | **Filtrar quem recusou antes de ligar** (motivo + nota da perda). | 3 leads que já tinham recusado foram ligados no mesmo dia |
| 10 | **Número que deu certo vira o único.** | ligou em outros números do lead: caiu em escritório errado, pareceu insistência |
| 11 | **Número errado tira só aquele número.** | `nao_ligar` bloqueava o lead inteiro |
| 12 | **Uma ligação por vez / card = quem está na linha.** | card mostrava o próximo e o SDR chamou a pessoa pelo nome errado |
| 13 | **Nunca fila pequena sozinha.** | discador ocioso esperando o registro da API |
| 14 | **Transcritor sempre com o `.venv`.** | transcrição parada 2 dias em silêncio |
| 15 | **Pasta nova precisa de `fila_completa.csv`.** | transcritor quebrou numa pasta nova |
| 16 | **Todo retorno na agenda, inclusive os vagos.** | "semana que vem" ficou só na planilha |
| 17 | **`date` antes de escrever dia da semana.** | mensagem com "terça" quando era segunda |
| 18 | **WhatsApp só depois de ler a conversa e conferir o número no cabeçalho.** | mensagem de um lead foi parar na conversa de outro (a conversa anterior ainda estava na tela) |
| 19 | **WhatsApp `FALHOU/CONFERIR` → olhar antes de reenviar.** | risco de mensagem duplicada |
| 20 | **E-mail: "conversei com sua equipe", sem nome tirado da transcrição.** | o Whisper inventou um nome que não existia |
| 21 | **Validar todo link antes de enviar.** | e-mail saiu com landing page de case fora do ar |
| 22 | **Reunião no Enriquece é o ÚLTIMO passo do Enriquece; nunca "Usar nesta aba".** | convite saiu com dados incompletos; ramal tomado pelo webphone do Enriquece |
| 23 | **mktlab só por `ref`; fases uma a uma.** | clique por coordenada caiu em outro lead |
| 24 | **Scripts nunca abrem aba nem roubam a tela do SDR.** | abria aba sozinho no meio da ligação |
| 25 | **Um discador por ramal.** | dois discadores disputando o mesmo ramal |
| 26 | **Pausar com `PAUSA`, nunca matando o processo.** | restart sem retomada religou para quem tinha acabado de marcar |
| 27 | **Respostas de 1 linha durante as ligações; padrão conhecido = executar direto.** | demora e texto longo entre ligações |

---

## 17. Como falar com o Claude

- **Durante as ligações:** ele responde em 1 linha ("L23: reunião qui 10h com Pedro — Enriquece, mktlab e WhatsApp feitos").
  Caixa postal e discagem: silêncio. No máximo 1 pergunta curta por vez.
- **Corrigiu? Diga "lembra disso"**: a regra vira memória e não se repete. É assim que o sistema melhora: **cada bronca vira regra**.
- **Seja explícito ao liberar autonomia** e diga a data. O Claude guarda e não pergunta de novo.
- **Peça crítica, não elogio:** o relatório diário tem que apontar onde você travou.
- **Delegue tudo que não é falar:** se você está digitando algo entre ligações, isso devia estar com o Claude.

---

## 18. Problemas comuns e solução

| Sintoma | Solução |
|---|---|
| Nada liga, card "Aguardando…" | webphone offline ou ramal ocupado; após 15 min o log mostra `ALERTA` |
| `PARANDO: http=404` | ramal ou token errado no `.env` |
| Lacuna de 2–3 min entre ligações | webphone preso depois de caixa postal: desligue na hora (ou use o `ouvinte.py`) |
| Card em branco ou parado | servidor caiu: `retomar` reabre; ou suba de novo e reabra o `card.html` |
| Transcrição não anda | rodando sem o `.venv`; ou faltou `fila_completa.csv` na pasta |
| Lead conversou e voltou para a fila | acrescente a linha em `nao_ligar.txt` |
| Lead bloqueado, mas era caixa postal | tire do `nao_ligar.txt` e ponha `linha,,` em `retornos.csv` |
| Retorno não saiu | a linha está no `nao_ligar.txt`, ou o `retornos.csv` está sem cabeçalho |
| `SEM_TOKEN` no Enriquece | abra o Enriquece no Chrome do SDR; o Claude reenvia o pendente |
| WhatsApp não envia | Chrome do SDR fechado ou WhatsApp Web deslogado; leitura não feita nos últimos 15 min |
| Muitos `NUMBER_CHANGED` | normal em base antiga (~1/3) |
| Rotina das 19h não rodou | computador desligado (roda ao ligar) ou login do `claude` vencido (`claude setup-token`) |

**API4COM, para saber:** `POST /calls` responde em ~1 s mas não diz quando a ligação acaba; o registro aparece 40–60 s depois;
424 = ramal ocupado; 422 = número inválido; os horários vêm em Brasília mesmo com "Z" no fim (não converter o fuso);
limite de **15 disparos/min por ramal**; o saldo é compartilhado (avise o gestor antes de volume grande).

---

## 19. Gestão: metas, gargalo e relatório diário

### 19.1 Metas
Estão no **Sales Hub** (seletor de mês no canto superior direito): ligações, conectadas, % conectada→marcada, reuniões marcadas e realizadas,
leads abertos. Salve as do mês na memória e atualize quando o mês virar.

### 19.2 O gargalo (teoria das restrições)
Exemplo real do SDR que montou o sistema, em nov/2026: **111% da meta de ligações**, mas conversão conectada→marcada de **3% contra 6%**
de meta, e comparecimento (marcada→realizada) de 56%. **O gargalo não era volume.** Por isso:
- toda conversa boa termina com **dia e hora**;
- todo retorno entra na agenda **na hora**;
- toda reunião recebe confirmação na **véspera e 1 h antes**;
- proteja os blocos de ligação (a tarde costuma converter melhor); não empurre mais volume para compensar conversão.

### 19.3 Relatório diário (automático)
1. **19h, seg–sex, no seu computador** (`mac/rotina_fim_do_dia.command` pelo launchd; Windows: Agendador de Tarefas):
   `enriquece.py vincular` → `historico.py atualizar` → `painel_diario.py` (ligações do dia no Enriquece + discador, retornos pendentes/vencidos)
   → sobe `painel-AAAA-MM-DD` numa pasta do Drive (`DRIVE_PASTA_ID`). Computador desligado às 19h → roda ao ligar.
2. **7h30, seg–sex, na nuvem** (crie com **/schedule**, conectores Drive, Sheets, Calendar e Gmail): lê os painéis + suas planilhas + agenda e
   manda para o **seu** e-mail "Relatório SDR — {dia} DD/MM" com: ritmo vs. meta do mês, onde travou (conversão, comparecimento, retornos
   vencidos), leads quentes, e **3–5 ações do dia** (trocar lista, volume, horário, abordagem, retornos). **Análise crítica, não elogio.**
3. O login do `claude` usado pela rotina vence: gere um token com `claude setup-token` e guarde no arquivo que a rotina lê.

### 19.4 Relatório semanal (sexta)
*"Gera o relatório da semana no mesmo formato da anterior"*: ligações, leads trabalhados, atendidas ≥15 s, conversas reais, reuniões,
retornos pendentes, % de números inválidos, objeções e aberturas que funcionaram, ajustes no sistema e onde parou.

---

## 20. Segurança e LGPD

- **Token e `.env`:** só no seu computador. Nunca em chat, planilha, e-mail, print, memória do Claude ou commit.
- **Gravações e transcrições** têm dados pessoais: ficam **só no seu computador** (a transcrição é local). Não compartilhe `gravacoes/`.
- **Nunca compartilhe:** `.env`, `listas/*/gravacoes`, `dados/`, `chrome-sdr/`, filas, `resultados.csv`, logs.
- Para passar o sistema a alguém: **link do repositório**, nunca a sua pasta em uso.
- Dados de leads só na planilha, no Enriquece, no mktlab e na sua máquina. Não cole lista de leads em serviço externo.
- Respeite quem pediu para não ser contatado. Não repita CPF/dados pessoais em mensagens. Não leia conversas pessoais além do necessário.

---

## 21. Prompt de arranque

Abra o Claude Code na raiz do repositório e cole (preencha os `<…>`):

```
Você vai ser meu assistente SDR na V4 Company. Eu só falo ao telefone; todo o resto é seu.
Leia o CLAUDE.md e o MANUAL-MESTRE.md desta pasta antes de tudo.

MEUS DADOS (pergunte numa mensagem só o que faltar):
- Nome: <NOME> | Assinatura: <Nome> - V4 Company | E-mail V4: <EMAIL>
- Ramal API4COM: <RAMAL>. Token e ramal estão no .env; leia de lá e nunca escreva o token em lugar nenhum.
- Planilha: <LINK>, aba <ABA>. Status na coluna <X> (<opções>), observações na coluna <Y>. Não mexa em outras colunas.
- Frente: <A leads perdidos | B reunião sem venda | C outbound personalizado>
- Closers da minha unidade: <NOMES>
- Metas do mês (Sales Hub): <ligações / conectadas / marcadas / realizadas>

AUTONOMIA: pode fazer 100% por você planilha, agenda, WhatsApp, e-mail, Enriquece (menos BANT) e mktlab, sem me pedir.
Só com ordem minha: mudar status/cadência no Enriquece, ganho/perdido, apagar dados.

MONTAGEM: configure comigo seguindo a seção 1 do CLAUDE.md, teste cada passo, salve na memória as regras da
seção 16 do manual (com o porquê), meus dados e a autonomia acima. Avise em 1 linha quando estiver pronto.

QUANDO EU DISSER "BORA LIGAR": contexto de cada lead no card, abra o card e confirme, suba tudo, tire o PAUSA,
arme o Monitor e processe cada ligação na hora, sem eu pedir.

COMO FALAR COMIGO: estou ligando ao vivo. Respostas de 1 linha, no máximo 1 pergunta por vez, decida pelo óbvio.
```

---

## 22. Checklist diário

**Antes de ligar**
- [ ] Li o relatório das 7h30
- [ ] Webphone online, headset, Chrome do SDR (WhatsApp + Enriquece) aberto
- [ ] "lê o progresso e monta a fila de hoje"
- [ ] Retornos do dia/vencidos no topo
- [ ] Contexto de cada lead no card (`obs_card.json`)
- [ ] **Card aberto e conferido** → só então "bora ligar"
- [ ] Monitor armado

**A cada conversa (o Claude faz, você confere a linha de aviso)**
- [ ] Planilha (status + obs)
- [ ] Retorno → agenda + `retornos.csv` + Enriquece + WhatsApp (se decisor)
- [ ] Material → WhatsApp + e-mail com links validados
- [ ] Reunião → Enriquece (menos BANT) → reunião no Enriquece → mktlab → contato → 2 WhatsApps → planilha
- [ ] Recusa → bloqueio na hora · Número errado → só aquele número

**Fim do dia**
- [ ] "pausa e fecha o dia"
- [ ] Nenhuma linha trabalhada sem status
- [ ] Todos os retornos na agenda
- [ ] `vincular` no Enriquece
- [ ] Progresso atualizado na memória
- [ ] Confirmações de reunião de amanhã programadas
