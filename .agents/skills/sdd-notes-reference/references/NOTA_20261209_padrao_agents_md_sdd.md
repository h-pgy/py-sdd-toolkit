# Padrao de AGENTS.md / CLAUDE.md para Desenvolvimento Assistido por IA (SDD v2 e Progressive Disclosure)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #agents-md, #claude-md, #sdd, #progressive-disclosure, #gestao-de-contexto, #skills, #git-policy, #git-branch, #orcamento-instrucoes, #python, #py-sdd-toolkit

---

## Contexto e Motivacao

Padrao reutilizavel para os arquivos `AGENTS.md` e `CLAUDE.md` na raiz dos projetos que adotem o fluxo SDD v2 via `py-sdd-toolkit` (`sdd init`), pre-configurado para a stack Python do autor (`uv`, `pytest`, `ruff`, `mypy`) e facilmente sobrescrevivel caso algum projeto utilize outra stack. Define os comandos deterministicos parseaveis pela CLI `sdd`, a politica de 1 branch por epico (`<epico>`), o orcamento enxuto de instrucoes, a politica de Progressive Disclosure via `docs/references/` (com destaque para `docs/references/architecture.md`) e os guardrails inegociaveis (como a proibicao de commits por IA e a delegacao de regras de estilo ao linter).

## Conteudo / Decisao / Regras

### 1. Integracao com Spec-Driven Development (SDD v2) e Fluxo de Skills

- Estruturar o desenvolvimento em Epicos (`specs/<epico>/<NN_nome_spec>/`) com tasks granulares em `tasks/<NN_nome_task>/` (`task_type: task | bugfix | refactor`), executando uma etapa ou uma task por sessao com limpeza de contexto (`/clear`) entre elas:
  1. Ideacao (`sdd-ideation`)
  2. Mock Visual Condicional (`sdd-ui-mock`, acionado quando `requires_ui_mock: true`, documentando delta em `MOCK.md` sem promover ainda ao Design System)
  3. Planning / Spec Macro (`sdd-planning`, que consulta `docs/references/architecture.md`, aciona `sdd-code-discovery` e, apos aprovacao humana, fecha `IDEACAO.md`/`MOCK.md`, grava `base_commit` na `SPEC.md` e promove o delta visual ao Design System)
  4. Decupagem em Tasks e Fast-Track (`sdd-breakdown`, alinhado a `docs/references/architecture.md`)
  5. Testes TDD - Red Phase com Stubs (`sdd-tdd`, por task `task` ou `bugfix`; pulado em `refactor`)
  6. Implementacao - Green Phase + Linter (`sdd-implementation`, por task `task` ou `bugfix`, consultando `docs/references/architecture.md`)
  7. Revisao Adversarial e Convergencia (`sdd-review`, somente leitura apos todas as tasks, gerando `REVIEW.md` enxuto a partir de `sdd diff`)
  8. Refatoracao Estrutural (`sdd-refactor`, por task `refactor` aprovada, consultando `docs/references/architecture.md` e sem jamais alterar testes)
- Orquestrar o fluxo obrigatoriamente via skill master (`sdd-workflow`) e CLI deterministica `sdd` (`py-sdd-toolkit`).

### 2. Bloco Deterministico de Comandos (Contrato de Parse para CLI sdd)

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
- Agentes devem sempre acionar testes e linter via `sdd test` e `sdd check` (contrapressao de contexto: saida minima no sucesso e apenas falhas no erro).

### 3. Politica Estrita de Git, Branch por Epico e Checkpoints Humanos

- Uma branch por epico: cada epico em `specs/<epico>/` deve ser desenvolvido na branch Git com o nome exato `<epico>` (sem prefixos). Nao se cria branch separada por spec.
- Validacao deterministica: a CLI `sdd` (`init-spec` e `gate`) valida se a branch atual e exatamente `<epico>` e bloqueia (fail-fast) caso esteja na `main` ou em outro epico, instruindo o usuario a trocar/criar a branch (ou via `sdd new-epic <epico>`).
- Proibicao absoluta de escrita Git por IA: agentes de IA NUNCA devem executar `git commit`, `git push`, `git checkout`, `git reset --hard` ou alterar historico/branch Git.
- Quem troca de branch, revisa o diff e commita (padrao: 1 commit por task concluida) e exclusivamente o desenvolvedor humano.
- Ao concluir cada task verde (ou marco relevante aprovado), o agente deve apenas sugerir um checkpoint de commit humano antes da limpeza de contexto (`/clear`).

### 4. Orcamento de Instrucoes e Proibicao de Regras de Estilo

- Meta de tamanho enxuto: o `AGENTS.md` / `CLAUDE.md` da raiz deve ser mantido abaixo de 60 a 120 linhas, contendo exclusivamente informacoes universalmente aplicaveis a qualquer sessao (WHAT, WHY e HOW essenciais), preservando o orcamento pratico de instrucoes do modelo (~150-200 instrucoes totais ja descontando o system prompt do harness).
- LLM nao e linter: e expressamente proibido colocar regras de estilo, formatacao, convencoes de indentacao ou checagens sintaticas no `AGENTS.md`. Toda verificacao de estilo e qualidade estatica deve ser delegada a ferramentas deterministicas configuradas em `SDD_CHECK_CMD` (`ruff` e `mypy`).
- Evitar geracao automatica (`/init` de agentes) sem curadoria humana: cada linha do `AGENTS.md` entra em todas as sessoes e impacta todo o fluxo.

### 5. Estrategia de Progressive Disclosure (docs/references/)

Manter o `AGENTS.md` / `CLAUDE.md` raiz enxuto para nao sobrecarregar a janela de contexto do agente. Centralizar documentos de referencia do projeto dentro de `docs/references/`, mapeados na raiz com gatilhos explicitos de leitura sob demanda ("consulte obrigatoriamente quando..."):
- Arquitetura do Projeto (`docs/references/architecture.md`) -> leitura obrigatoria em `sdd-planning`, `sdd-breakdown`, `sdd-implementation` e `sdd-refactor` sempre que especificar funcionalidades, quebrar tarefas ou criar/alterar modulos e camadas. Define camadas, fronteiras de dependencia, padrao Ports & Adapters, DTOs de input/output, excecoes por dominio e estrutura de diretorios.
- Testes e Sandboxes (`docs/references/testing.md`) -> ler ao escrever/rodar testes (`sdd-tdd`) ou criar fixtures/doubles de sandbox.
- Design System (`docs/references/design-system.md`) -> ler apenas quando a spec envolver mudancas visuais/UI (`requires_ui_mock: true` em `sdd-ui-mock`, `sdd-planning` e `sdd-implementation`).
- Referencia rapida (`README.md`) -> comandos gerais de execucao e ambiente do projeto.

### 6. Guardrails Arquiteturais na Raiz

Declarar no `AGENTS.md` / `CLAUDE.md` apenas regras curtas, objetivas e verificaveis especificas do repositorio alvo (ex.: direcao de dependencias entre camadas, proibicao de acoplamento horizontal entre subdominios, restricoes criticas de ambiente) que nao possam ser garantidas pelo linter, delegando o detalhamento estrutural e exemplos para `docs/references/architecture.md`.

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Empacotamento e estrutura do toolkit: `NOTA_20261210_empacotamento_shipping_cli_pypi`.
- Skills SDD associadas no mesmo caderno: `sdd-workflow`, `sdd-ideation`, `sdd-ui-mock`, `sdd-planning`, `sdd-breakdown`, `sdd-tdd`, `sdd-implementation`, `sdd-review`, `sdd-refactor` e `sdd-code-discovery`.
- Referencias teoricas no caderno: AGENTS.md Specification (agents.md) e HumanLayer - Writing a good CLAUDE.md.
