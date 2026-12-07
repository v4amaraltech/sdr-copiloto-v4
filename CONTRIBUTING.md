# Como contribuir

Este repositório centraliza a evolução do sistema de SDR. Achou uma melhoria? Abra um PR.

## Passo a passo (via fork)

1. No GitHub, clique em **Fork** (canto superior direito) para criar a sua cópia.
2. Clone o SEU fork: `git clone https://github.com/SEU_USUARIO/sdr-copiloto-v4.git`
3. Crie uma branch para a melhoria: `git checkout -b melhoria-nome-curto`
4. Faça a mudança e confira: `git status` e `git diff`
5. Commit e push: `git add <arquivos>`, `git commit -m "o que mudou"`, `git push -u origin melhoria-nome-curto`
6. No GitHub, abra o **Pull Request** para `v4amaraltech/sdr-copiloto-v4` (branch `main`) e preencha o template.
7. Aguarde a revisão. Pode haver pedido de ajuste: é só dar novo push na mesma branch.

Para pegar as melhorias que já entraram: no seu fork, use **Sync fork** no GitHub e depois `git pull`.

## Regras

- Um PR por melhoria, com o "porquê" na descrição.
- Nunca suba dados pessoais ou segredos: `.env`, token, ramal, planilhas, gravações, transcrições, filas, resultados, nomes e telefones de leads. O repositório é público e o histórico não se apaga.
- Use `git add` com nomes de arquivo, em vez de `git add -A`, se não tiver certeza do que está na pasta.
- Mudou uma regra do sistema? Atualize o `MANUAL-MESTRE.md` no mesmo PR, com o erro que gerou a regra.
- O `.env.example` mostra só os NOMES das variáveis, nunca valores.
