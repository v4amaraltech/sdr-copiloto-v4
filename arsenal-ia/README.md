# Material.Ai

Projeto iniciado em 30/11/2026.

## Objetivo

Centralizar toda a base de cases e conhecimento. Quando um lead de um segmento pedir material, o Claude encontra o material certo desse segmento e prepara o envio.

## Estrutura

```
cases/          um arquivo ou subpasta por case (PDF, link, resumo)
conhecimento/   materiais de apoio: dores do setor, argumentos, apresentações
INDICE.md       mapa segmento → materiais (criado quando os primeiros entrarem)
```

Cada material precisa de, no mínimo: segmento, nome do cliente, resultado principal e o arquivo ou link.

## Fluxo quando um lead pede material

O SDR manda o contexto do lead aqui no chat (print, resumo de ligação, conversa). A entrega também é aqui: o SDR copia e envia.

1. Ler o contexto: segmento, porte, dor citada, momento (frio, pós-ligação, pediu material).
2. Buscar no [INDICE.md](INDICE.md), começando pela planilha matriz. Se o segmento não tiver case, usar o mais próximo e avisar.
3. Responder com:
   - **Material escolhido:** 1 a 3 links, o mais aderente primeiro, com uma linha de porquê.
   - **Mensagem pronta:** curta, em tom de conversa, ligada à dor que o lead citou e com o link.
4. Não enviar nada por conta própria.

## Pendências

- Hub de materiais (fora do ar no momento).
