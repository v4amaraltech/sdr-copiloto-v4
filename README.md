# V4 SDR Copilot

Discador automático + Claude Code como assistente do SDR. **O SDR só fala ao telefone**: o discador liga pela lista
no ramal API4COM, o card do lead aparece na tela, cada ligação é gravada e transcrita no computador do SDR, e o
Claude preenche a planilha, agenda retornos e reuniões, atualiza Enriquece e mktlab e manda WhatsApp e e-mail.

Também inclui o **NaPinça.IA** (garimpo de leads de alta qualidade) e o **Arsenal IA** (cases e materiais por segmento).

## Estrutura

```
MANUAL-MESTRE.md          manual completo para o SDR (leia primeiro)
CLAUDE.md                 instruções que o Claude Code segue (comece por aqui)
CHANGELOG.md              o que mudou em cada versão
.env.example              modelo de configuração (copie para .env; nunca faça commit do .env)
sistema/                  código (Python): discador, transcrição, card, Enriquece, WhatsApp, histórico, painel
windows/                  lançadores .bat (instalar, abrir Chrome do SDR, iniciar, pausar, retomar, parar)
mac/                      lançadores .sh equivalentes + rotina de fim do dia
listas/exemplo/           formato de uma lista (fila, nao_ligar, numero_errado, retornos, obs_card)
docs/                     guias completos (Windows e Mac), workflow de reunião marcada, integrações
napinca-ia/               NaPinça.IA: README, playbook, scripts de filtro e cases por segmento
arsenal-ia/               Arsenal IA: índice de cases, materiais e e-mails que funcionam
dados/                    gerado em uso (painel, estado). Ignorado pelo git.
```

## Começo rápido

**Windows**
1. `windows\INSTALAR.bat`
2. Preencha o `.env` (token, ramal, chave do Enriquece, seu nome).
3. `windows\ABRIR_CHROME_SDR.bat` → login no WhatsApp Web e no Enriquece.
4. Abra o Claude Code na raiz e diga: **"leia o CLAUDE.md e configure o sistema comigo"**.

**Mac**
1. `mac/instalar.sh`
2. Preencha o `.env`.
3. `mac/abrir_chrome_sdr.sh` → login no WhatsApp Web e no Enriquece.
4. Claude Code na raiz: **"leia o CLAUDE.md e configure o sistema comigo"**.

No dia a dia: `iniciar_discador <lista>` (abre o card e só libera depois da sua confirmação), `pausar`, `retomar`, `parar_tudo`.

## Requisitos

Python 3.11+, Google Chrome, Claude Code, ramal e token API4COM, acesso ao Enriquece AI e ao mktlab,
conectores Google (Sheets, Calendar, Gmail, Drive) ligados no Claude.

## Documentação

| Documento | Conteúdo |
|---|---|
| `MANUAL-MESTRE.md` | **Tudo em um só lugar**: projetos, habilidades, o que você fala → o que acontece, workflows, modelos, regras e o erro que gerou cada uma |
| `CLAUDE.md` | Regras do assistente: o que fazer a cada ligação, regras do discador, mensagens padrão |
| `docs/WORKFLOW-REUNIAO-MARCADA.md` | Passo a passo quando o lead marca reunião (Enriquece → mktlab → WhatsApp) |
| `docs/INTEGRACOES.md` | API4COM, Enriquece (IDs dos campos), mktlab, WhatsApp Web, Google, Econodata |
| `docs/GUIA-COMPLETO-WINDOWS.md` / `docs/GUIA-COMPLETO-MAC.md` | Guia completo de instalação e operação |
| `napinca-ia/PLAYBOOK_NaPinca_IA.md` | Método de garimpo NaPinça.IA |
| `arsenal-ia/INDICE.md` | Onde achar cases e materiais por segmento |

## Segurança e LGPD

- **Nunca** faça commit de `.env`, gravações, listas de leads, `dados/` ou `chrome-sdr/`. O `.gitignore` já bloqueia;
  confira com `git status` antes de cada commit.
- O repositório deve ser **privado** na organização da V4.
- Dados de leads ficam na planilha, no Enriquece, no mktlab e na máquina do SDR.

## Como contribuir

1. Crie uma branch (`melhoria/<assunto>`), faça a mudança e descreva no `CHANGELOG.md`.
2. Abra um pull request. Regras novas do processo entram no `CLAUDE.md` (o Claude de cada SDR lê de lá).
3. Depois do merge, cada SDR roda `git pull` para receber a atualização.
