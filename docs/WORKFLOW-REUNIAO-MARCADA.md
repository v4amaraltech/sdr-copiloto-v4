# Workflow: lead marcou reunião

Tudo abaixo é feito **pelo Claude, sozinho, logo que a ligação cai**. O SDR só fica na linha.
A ordem importa: **a reunião no Enriquece é sempre o último passo do Enriquece**, porque o convite e o briefing
do closer saem com os dados que estiverem no card naquele momento.

## 1. Ler a ligação

Transcrição inteira (`listas/<lista>/gravacoes/*.txt`). Tire dela:

- quem marcou (nome e cargo) e quem vai participar (decisor, sócio, gerente);
- **dia e horário** combinados (confira o dia da semana com `date`);
- **closer**: o SDR costuma dizer na ligação ("marco para o Pedro Neves..."). Hoje são **Pedro Neves** ou **Vinicius Mercante**;
- e-mails ditados (se o áudio estiver confuso, reouça o trecho com o modelo `medium` e compare com os e-mails do card);
- dores, números (leads/mês, mídia, faturamento, time comercial) e contexto para o closer.

## 2. Enriquece: completar tudo, MENOS o BANT

O BANT (campos B, A, N, T) é do SDR. **Não sobrescreva o que ele já preencheu.** Preencha o que estiver vazio:

| Campo | De onde vem |
|---|---|
| Site, Instagram | Card/enriquecimento. Se faltar: Biblioteca de Anúncios da Meta → página do anunciante → links do anúncio (Instagram/WhatsApp/site). |
| Perfil do Lead (DISC) | Jeito que o lead falou na ligação (Dominante, Influente, Analítico, Estável). |
| Tier | Não ICP, Tiny, Small, Medium, Large, Enterprise (porte/faturamento). |
| Faturamento do último mês | O que o lead disse ou estimativa da Econodata. Campo de moeda: em reais (ex.: `256000`). |
| Oportunidades, Gaps da ligação, Observação Decisor | Resumo curto e objetivo da ligação. |
| Telefones e e-mails | Acrescente os novos. **E-mail ditado na ligação entra no cadastro antes de agendar.** |
| Biblioteca Meta / Google | Links das bibliotecas de anúncios. |

Se o lead não existir no Enriquece, cadastre (`POST leads`). Conflito 409 = o CNPJ já existe com outro usuário: avise o SDR.

## 3. Enriquece: agendar a reunião (último passo)

Card do lead → aba **"Agendar reunião"**. Use o Claude in Chrome (cliques por `ref`).
**Nunca clique em "Usar nesta aba" do webphone**: isso toma o ramal do discador.

| Campo | Valor |
|---|---|
| Título | Já vem: "V4 Company + {EMPRESA}" |
| Descrição do convite | Padrão (não mexer) |
| Responsável | **Closer** citado na ligação (Pedro Neves ou Vinicius Mercante) |
| Faturamento estimado (R$) | **Obrigatório.** Digite em reais sem centavos (`180000` = R$ 180.000). Confira o valor na tela. |
| Duração | **1h30** (sempre) |
| Data e Hora | Calendário + horário (08:00–18:00, de 15 em 15 min) |
| E-mails dos participantes | Já vem preenchido (lead, closer, SDR). **Defina a lista inteira de uma vez** (form_input); digitar insere no meio. |
| Gerar link do Google Meet | Marcado |

"Closer ocupado neste horário" → pergunte ao SDR (ou escolha outro horário combinado com o lead).
Depois de agendar, o Enriquece abre "Enviar invite via WhatsApp": **feche (X)**. A mensagem enviada é a do modelo do SDR (passo 6).
O evento cai na Google Agenda do SDR com o link do Meet: pegue o link de lá.

## 4. CRM mktlab

1. **Cadastrar** (botão "Adicionar"): Nome, Celular, Canal de aquisição **Prospecção Fria**, Canal de origem
   **Lista de Leads Frios** (escolha depois da aquisição, porque trocar a aquisição zera a origem), Empresa,
   Temperatura **Morno**, Nacionalidade **Brasileira**, CNPJ (obrigatório no board OUTBOUND).
   "Lead já existe com este CNPJ" = ex-cliente/lead de outra pessoa: peça ao SDR outro CNPJ do grupo ou a transferência.
2. **Responsável** → o SDR (o sistema atribui sozinho a outra pessoa).
3. **Informações da Reunião** → Data/hora (`dd/mm/aaaa HH:mm`) e **Closer Responsável pela reunião**
   (no mktlab o Pedro aparece como "Pedro Augusto de Oliveira Neves"; busque por "Pedro"). O closer é obrigatório para entrar em SQL.
4. **Mover para Reunião agendada (SQL)** fase por fase: Entrada → Tentativa de conexão → Conexão estabelecida → SQL
   (pular fase dá "não estão ligados").

Use o Claude in Chrome com cliques por `ref`. Clique por coordenada já caiu em outro lead; depois de qualquer clique
errado, confira o Histórico do lead afetado.

## 5. Contato

Salvar no app Contatos (Mac) / Google Contatos como **`{Nome do lead} - {Nome da empresa}`**, só isso.

## 6. WhatsApp de confirmação (2 mensagens separadas)

Leia a conversa antes (`whats ... ler`). Modelo exato no `CLAUDE.md`, seção 5. Se o envio voltar `CONFERIR`, **olhe a
conversa antes de reenviar** (mensagem longa pode ter ficado na caixa de texto).

## 7. Planilha e aviso

Status MQL + observação (data, quem marcou, dia/hora, closer, dores, números, contatos). Avise o SDR em uma linha.
