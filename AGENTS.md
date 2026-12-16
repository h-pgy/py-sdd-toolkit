# AGENTS.md — py-sdd-toolkit

Este repositorio desenvolve o pacote Python `py-sdd-toolkit` (CLI deterministica e motor de governanca para Spec-Driven Development — SDD v2) usando **dogfooding** do proprio fluxo SDD.

## 1. Configuracao Deterministica de Comandos (SDD)

<!-- SDD-CONFIG-START -->
SDD_TEST_CMD: "uv run pytest -q --tb=short --no-header"
SDD_CHECK_CMD: "uv run ruff check . && uv run mypy ."
<!-- SDD-CONFIG-END -->

- `SDD_TEST_CMD` executa sempre a suite completa do projeto. Nunca chute comandos de teste ou linter fora deste bloco.
- Toda verificacao de formatacao, estilo e tipagem estatica e delegada a `SDD_CHECK_CMD` (`ruff` e `mypy`).

## 2. Fluxo SDD e Isolamento de Contexto

- Todo desenvolvimento segue `specs/<epico>/<NN_nome_spec>/` com tasks granulares em `tasks/<NN_nome_task>/` (`task_type: task | bugfix | refactor`), orquestrado pela skill `sdd-workflow`.
- Execute uma etapa (ou uma task) por sessao e limpe o contexto (`/clear`) entre etapas.

## 3. Politica Estrita de Git

- **1 branch por epico:** a branch Git ativa deve ter o nome exato `<epico>` (nunca `main` ou `master`).
- **Proibicao absoluta de escrita Git por IA:** NUNCA execute `git commit`, `git push`, `git checkout`, `git reset` ou qualquer comando que altere historico ou troque de branch.
- Revisao de diff, trocas de branch e commits (padrao: 1 commit por task concluida) sao responsabilidade exclusiva do usuario humano.

## 4. Guardrails Arquiteturais Inegociaveis

- **Direcao de dependencias:** `cli/` -> `app/` -> `services/domain/` (via portas `typing.Protocol`) e `services/integrations/` -> `services/utils/`.
- **Isolamento de dominio:** submodulos em `services/domain/` NUNCA importam submodulos irmaos nem adapters concretos de `services/integrations/`.
- **Isolamento por task (`task_type: task`):** toda nova logica nasce em arquivos `.py` novos; edicoes em arquivos existentes restringem-se a `allowed_wiring_files` (ou tasks `bugfix`/`refactor`).
- **Rastreabilidade:** toda `class` ou `def` nova carrega `# sdd-task: specs/<epico>/<spec>/tasks/<task>/TASK.md` imediatamente acima da assinatura.

## 5. Progressive Disclosure (`docs/references/`)

Consulte os documentos abaixo sob demanda conforme o gatilho indicado:

| Documento | Quando Consultar Obrigatoriamente |
|---|---|
| [docs/references/architecture_standard/README.md](docs/references/architecture_standard/README.md) | Padrão arquitetural universal SDD (índice + guias sob demanda: `services_modules.md`, `app_layer.md`). |
| [docs/references/architecture.md](docs/references/architecture.md) | Em `sdd-planning`, `sdd-breakdown`, `sdd-implementation`, `sdd-review` e `sdd-refactor` ao desenhar, fatiar ou criar/alterar modulos, camadas, DTOs, portas e excecoes (especializacao do `architecture_standard/README.md`). |
| [docs/references/code_conventions/README.md](docs/references/code_conventions/README.md) | Em `sdd-implementation`, `sdd-review` e `sdd-refactor` (índice por elemento: granularidade, classes, funções/métodos, DTOs, exceções, configuração/globais e isolamento por task). |
| [docs/references/testing.md](docs/references/testing.md) | Em `sdd-tdd` e `sdd-implementation` ao planejar `TESTS.md`, criar stubs, doubles/fixtures de sandbox e validar integridade de hashes. |
| [README.md](README.md) | Visao geral do repositorio e comandos basicos de ambiente. |
| Skill `sdd-notes-reference` | Temporaria: consultar sob demanda (1 a 3 notas por vez) para validar contratos especificos de `F01`–`F25`, maquina de estados, contrato JSON ACI e DAG de ondas. |
