# NaPinça.IA

Projeto iniciado em 26/11/2026.

## Objetivo

Escolher a dedo ("na pinça") os melhores leads.

**Princípio:** pouquíssimo volume, alta qualidade.

## Perfil do lead

Empresa de **curva rápida de conversão** (ciclo de venda curto) que **já investe em anúncios**.

## Funil (rascunho — 26/11/2026)

1. **Garimpo nas bibliotecas de anúncios**
   - Meta (Biblioteca de Anúncios): 20 a 50 anúncios ativos (proposta em validação).
   - Google (Central de Transparência de Anúncios), aprovado: anunciante verificado, anúncio de Pesquisa nos últimos 30 dias, atividade há 3+ meses; prioridade para quem anuncia na Meta e no Google.
2. **Faturamento**: Econodata ou plataforma similar com faturamento estimado.
3. **Validação do CNPJ** antes de virar lista.
4. **Lista final**: poucos leads, todos de alta qualidade.

## Entrega

**Só a lista.** Nenhuma ação depois (sem buscar decisor, sem mensagem, sem CRM) a menos que haja comando explícito.

Colunas propostas: EMPRESA | CNPJ | SEGMENTO | Nº ANÚNCIOS META | ANUNCIA NO GOOGLE | FATURAMENTO ESTIMADO | MOTIVO DA ESCOLHA | LINKS (bibliotecas)

Colunas aprovadas em 26/11/2026.

## Perfil da empresa (26/11/2026)

- Nicho: **serviços** (margem alta).
- Ciclo de negociação e fechamento: ~1 semana e meia.
- Dono único ou no máximo 2 sócios (conferir no quadro societário).
- Faturamento médio de ~R$ 400 mil/mês, variando conforme o nicho.
- Segmentos (todos aprovados em 26/11/2026):
  1. Odontologia estética e implantes
  2. Transplante capilar e estética/harmonização
  3. Cirurgia refrativa e cirurgia plástica (clínicas próprias)
  4. Emagrecimento, nutrologia e reabilitação
- **Excluídos para sempre:** advocacia e contabilidade.

## Execução

- Entrega em **Planilha Google**.
- Meta total: **100 leads**, em **4 levas de 30** com validação do usuário após a 1ª leva, no modelo quanti/quali (volume alto, qualidade alta).
- Econodata: o usuário tem conta e créditos, uso autorizado (login feito por ele).
- Planilha: <link da sua planilha de leads NaPinça>

## Método de garimpo na Meta (do jeito do usuário)

Digitar o **nome do segmento** na busca da Biblioteca de Anúncios (Brasil, anúncios ativos), ver quem aparece e **escolher a dedo** os anunciantes. Depois abrir a página de cada um para contar os anúncios ativos (faixa de 20 a 50).

## Diário da leva 1 (26/11/2026)

- 24 buscas na Meta → 447 anunciantes → 71 com 20–50 anúncios ativos (`dados/leva1_meta_20a50.tsv`).
- A contagem vem da própria biblioteca (página do anunciante, campo count). Muitas consultas seguidas → a Meta passa a devolver 0 (limite). Espaçar as consultas.
- Econodata: busca por nome grátis (www.econodata.com.br/consulta-empresa?searchWord=...), página da empresa mostra sócios, porte e Simples grátis; faturamento = 1 crédito.
- Achar o CNPJ: busca na web é ruidosa. Melhor caminho: link de destino dos anúncios → site da clínica → CNPJ no rodapé.
- Econodata grátis tem limite de consultas: após ~65 buscas a conta foi bloqueada ("Você atingiu o limite de consultas"), inclusive para desbloquear faturamento. Dados da Receita (sócios, Simples, capital, porte) vêm grátis da BrasilAPI (brasilapi.com.br/api/cnpj/v1/{cnpj}).
- Google conferido nos 9 (5 anunciam). Busca do Google Transparency: pelo nome/razão social na caixa de busca, ou ?region=BR&domain=<site>.
- Próximo: quando a Econodata liberar, usar a busca por nome dela (~60/dia) para a cauda longa + créditos no faturamento; e numa nova varredura priorizar anunciantes cujos anúncios levam a site próprio.
- Conclusão: clínica de 20–50 anúncios anuncia quase sempre para WhatsApp/Instagram. O gargalo é ligar página → CNPJ; a ferramenta certa é a busca por nome da Econodata (limite diário).

## Método 2: funil invertido (CNPJ → anúncio), desde 26/11/2026

1. Base aberta da Receita (nov/2026), filtrada por `scripts/filtra_receita.py`: CNAEs dos segmentos, matriz ativa, porte "Demais" (declarou > R$ 4,8 mi/ano), até 2 sócios. Resultado em `dados/receita_filtrada.csv` (zips apagados após filtrar).
2. Checar Google pela razão social (anunciante verificado) e Meta pelo nome fantasia (20–50 anúncios).
3. Validação V4 e créditos da Econodata só nos finalistas.
- Funil invertido (26/11/2026): Receita → ~50 mil empresas (segmentos, ativas, porte Demais, ≤2 sócios) → candidatos em `dados/candidatos_receita.json`, checados em lotes na Meta (`dados/lote_meta*.json`). Cerca de 1 lead aprovado a cada 12–15 empresas checadas.
- Lead que já foi cliente V4: marcar na planilha (abordagem de reativação). A pasta `dados/` é local e não vai para o repositório.
