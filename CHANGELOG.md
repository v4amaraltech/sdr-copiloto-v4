# Changelog

## 2026-12-07 — WhatsApp em balões
- `sistema/whats.py enviar` aceita vários balões (um por argumento, ou separados por `---` no `--arquivo`) e confere cada um.
- Padrão novo de mensagem: até 3 balões curtos (contexto → uma dor + um case → pergunta), em vez de um textão sem espaçamento. Regra no `CLAUDE.md`.

## 2026-12-07 — Manual mestre
- `MANUAL-MESTRE.md`: manual único e detalhado (projetos, habilidades, níveis de autonomia, catálogo "o que você fala → o que acontece", eventos do sistema → reação, workflows, todos os modelos de mensagem, regras com o erro de origem, relatório diário, checklist).
- Regras novas desde 02/12: contexto da última conversa no card antes de soltar a fila; ligação sem conversa também vai para a planilha; e-mail de material sem nome tirado da transcrição ("conversei com sua equipe"), todo link validado, assinatura automática do Gmail; central de cases interna nunca vai para o lead.

## 2026-12-02 — versão de repositório (Windows + Mac)

**Discador**
- **Cascata de números:** com vários telefones por lead, o próximo número só é discado quando o anterior esgotou as tentativas do dia sem atender ou era pessoa errada.
- **Uma ligação por vez:** a API aceitava um 2º disparo enquanto o ramal ainda tocava e o card mostrava o lead errado. Agora a próxima só sai quando a anterior tiver resultado (ou após 25 s).
- **Retorno combinado** fura a cascata (vai direto para o número combinado).
- **Card novo** (`sistema/card.html`): letra maior; topo com o número em ligação formatado; faixa de números-chave (anúncios Meta, Google, faturamento, decisor); esquerda = vulnerabilidades, cases, contato e links; direita = histórico, avisos, abertura e perguntas.
- **Histórico automático no card** (`sistema/historico_card.py`, a cada 60 s): nº de ligações, atendidas, ligações de hoje e as 3 últimas tentativas do lead (todos os números), direto do registro da API4COM.
- Regra operacional: número que já deu certo vira o único do lead (`numero_errado.txt` + `pulados_por_regra.txt`).

**WhatsApp**
- Quebras de linha corretas (antes "\n\n" virava 3 linhas em branco).
- Mensagem longa não fica mais parada na caixa: o envio espera o texto entrar.

**Workflow de reunião marcada** (`docs/WORKFLOW-REUNIAO-MARCADA.md`)
- Enriquece completo (menos BANT) → reunião agendada no Enriquece por último (1h30, closer Pedro Neves ou Vinicius Mercante) → mktlab (responsável, data/hora, closer, SQL) → contato `{Lead} - {Empresa}` → 2 WhatsApps de confirmação.

**Novo**
- Lançadores para Mac (`mac/`), painel diário (`sistema/painel_diario.py` + `mac/rotina_fim_do_dia.command`).
- NaPinça.IA (`napinca-ia/`) e Arsenal IA (`arsenal-ia/`) no mesmo repositório.
- `docs/INTEGRACOES.md` com todas as integrações e os IDs dos campos do Enriquece.

## 2026-12-01 — kit Windows
- Primeira versão para Windows (Chrome do SDR via DevTools, `.env`, lançadores `.bat`).

## 2026-11-30 — kit do time (Mac)
- Primeira versão replicável (`docs/GUIA-COMPLETO-MAC.md`).
