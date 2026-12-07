# Integrações

| Sistema | Para quê | Como o projeto acessa | Configuração |
|---|---|---|---|
| **API4COM** | Discagem click-to-call, registro e gravação das ligações | REST (`sistema/discador_api4com.py`, `transcrever.py`, `historico.py`) | `API4COM_TOKEN`, `RAMAL` no `.env` |
| **faster-whisper** | Transcrição local das gravações | `sistema/transcrever.py` (modelo `small`; trechos duvidosos com `medium`) | `pip install -r sistema/requirements.txt` |
| **Enriquece AI** (CRM de prospecção) | Leads, campos BANT/DISC/Tier, retornos, reuniões, ligações | Supabase REST com o token do login do Chrome do SDR (`sistema/enriquece.py` + `chrome_cdp.py`); agendamento de reunião pela tela (Claude in Chrome) | `ENRIQUECE_URL`, `ENRIQUECE_ANON` no `.env`; login no Chrome do SDR |
| **mktlab** (CRM V4) | Lead com reunião marcada: responsável, data/hora, closer, fase SQL | Tela, com Claude in Chrome (cliques por `ref`) | Login do SDR |
| **WhatsApp Web** | Retornos, material, confirmação de reunião | `sistema/whats.py` (Chrome do SDR, porta 9222): lê a conversa, cola e confere o envio | Login por QR code no Chrome do SDR |
| **Google Sheets** | Planilha de leads (status + observação) | Conector do Claude | claude.ai › Conectores |
| **Google Calendar** | Retornos (15 min) e reuniões (link do Meet) | Conector do Claude | idem |
| **Gmail** | E-mail de material ("{Empresa} + Material V4 Company") e relatório diário | Conector do Claude | idem |
| **Google Drive** | Painel/relatório diário | Conector do Claude + `mac/rotina_fim_do_dia.command` | `DRIVE_PASTA_ID` (opcional) |
| **Biblioteca de Anúncios Meta / Google Ads Transparency** | Garimpo NaPinça.IA, Instagram/site do lead | Navegador | — |
| **Econodata / BrasilAPI** | Faturamento estimado; sócios, Simples e capital (grátis) | Navegador / API pública | Conta Econodata do SDR |

## Campos do Enriquece (IDs dos campos personalizados)

| Campo | ID |
|---|---|
| Perfil do Lead (DISC) | `17b02e1b-1862-4e2e-86af-9aa529cc0bf5` |
| Tier | `ae60c6ff-d687-423f-abc0-1a4245822630` |
| Faturamento do último mês | `41c98df5-37f0-4eb4-bc4c-b81cae1ee5d7` |
| Biblioteca Meta | `52b04644-26c6-4df6-a981-d5378f872f62` |
| Biblioteca Google | `8505f857-001c-44a9-b771-8cf3c2ecefeb` |
| B (Budget) | `bc0b04b9-4661-4713-a609-4bca9dce51ce` |
| A (Autoridade) | `92a0c6a6-a6d0-48f5-9ed4-a3483f8e5324` |
| N (Necessidade) | `1aefbde3-cf14-478a-9156-744f448423e5` |
| T (Timing) | `b977200d-d256-48ad-a6a8-737072b1080d` |
| Oportunidades | `7f9b8b8b-891f-4d52-bda4-2874e2f05c33` |
| Gaps da ligação | `eed60d53-7fe5-4663-a6df-c1ad964d6dea` |
| Observação Decisor | `5d7289de-bea5-4eb9-9423-b17172ffd7cb` |
| Tipo de Produto | `56f34e1f-8a01-45ac-8fcd-6b1f32511a42` |

Os IDs valem para a organização V4 Company Amaral. Em outra organização, liste com `GET custom_fields?select=id,field_name`.

## Cuidados

- **Nunca** coloque token, `.env`, gravações ou listas de leads no repositório (o `.gitignore` já bloqueia).
- Os scripts do Enriquece **nunca abrem aba nem roubam a tela** do SDR.
- No Enriquece, **não clique em "Usar nesta aba"** do webphone: o ramal sai do discador.
- Um único discador por ramal.
