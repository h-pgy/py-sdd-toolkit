# Padrao de AGENTS.md / CLAUDE.md para Desenvolvimento Assistido por IA (SDD v2 e Progressive Disclosure)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #agents-md, #claude-md, #sdd, #gestao-de-contexto, #git-policy, #orcamento-instrucoes, #python, #py-sdd-toolkit

---

## Contexto e Motivacao

Padrao reutilizavel para os arquivos `AGENTS.md` e `CLAUDE.md` na raiz dos projetos que adotem o SDD via `py-sdd-toolkit` (`sdd init`): comandos deterministicos lidos pela CLI, orcamento de instrucoes e guardrails.

## Conteudo / Decisao / Regras

### 1. Bloco Deterministico de Comandos (Contrato de Parse para CLI sdd)

O `AGENTS.md` (ou `CLAUDE.md`) na raiz do projeto DEVE declarar o bloco estruturado abaixo em sintaxe fixa para leitura deterministica pela CLI `sdd` (sem heuristica nem inferencia). O padrao pre-definido para projetos Python do autor e:

```yaml
<!-- SDD-CONFIG-START -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."
<!-- SDD-CONFIG-END -->
```

Regras operacionais:
- `SDD_TEST_CMD` e obrigatorio (fail-fast: se ausente ou vazio, a CLI `sdd` aborta imediatamente). Deve sempre executar a suite completa do projeto para impedir regressoes silenciosas.
- `SDD_CHECK_CMD` executa o linter principal (`uv run ruff check .`) e, quando aplicavel ao projeto, a checagem de tipos (`uv run mypy .`), validados obrigatoriamente no fechamento de cada task em `sdd-implementation` e `sdd-refactor`. Em projetos de outra stack, basta substituir os comandos dentro do bloco.

### 2. Politica Estrita de Git e Checkpoints Humanos

- Proibicao absoluta de escrita Git por IA: agentes de IA NUNCA devem executar `git commit`, `git push`, `git checkout`, `git reset --hard` ou alterar historico/branch Git.
- Quem troca de branch e commita (padrao: 1 commit por task concluida) e exclusivamente o desenvolvedor humano.
- Ao concluir cada task verde (ou marco relevante aprovado), o agente deve apenas sugerir um checkpoint de commit humano antes da limpeza de contexto (`/clear`).

### 3. Orcamento de Instrucoes e Proibicao de Regras de Estilo

- Meta de tamanho enxuto: o `AGENTS.md` / `CLAUDE.md` da raiz deve ser mantido abaixo de 60 a 120 linhas, contendo exclusivamente informacoes universalmente aplicaveis a qualquer sessao (WHAT, WHY e HOW essenciais), preservando o orcamento pratico de instrucoes do modelo (~150-200 instrucoes totais ja descontando o system prompt do harness).
- LLM nao e linter: e expressamente proibido colocar regras de estilo, formatacao, convencoes de indentacao ou checagens sintaticas no `AGENTS.md`. Toda verificacao de estilo e qualidade estatica deve ser delegada a ferramentas deterministicas configuradas em `SDD_CHECK_CMD` (`ruff` e `mypy`).
- Evitar geracao automatica (`/init` de agentes) sem curadoria humana: cada linha do `AGENTS.md` entra em todas as sessoes e impacta todo o fluxo.

### 4. Guardrails Arquiteturais na Raiz

Declarar no `AGENTS.md` / `CLAUDE.md` apenas regras curtas, objetivas e verificaveis especificas do repositorio alvo (ex.: direcao de dependencias entre camadas, proibicao de acoplamento horizontal entre subdominios, restricoes criticas de ambiente) que nao possam ser garantidas pelo linter.

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Empacotamento e estrutura do toolkit: `NOTA_20261210_empacotamento_shipping_cli_pypi`.
- Referencias teoricas no caderno: AGENTS.md Specification (agents.md) e HumanLayer - Writing a good CLAUDE.md.
