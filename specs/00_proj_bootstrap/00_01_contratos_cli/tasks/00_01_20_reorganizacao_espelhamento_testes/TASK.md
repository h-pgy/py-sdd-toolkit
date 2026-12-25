---
approved: true
implemented: true
task_type: config
requires_tests: false
spec_version: 9
depends_on:
  - 00_01_18_refactor_arquitetura_e_simplicidade
  - 00_01_19_docs_referencia_testes
allowed_wiring_files:
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_01_gestao_de_erros/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_02_skill_registry/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_03_modelos_e_contexto_estado/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_04_estados_abstratos_e_validador/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_05_modelos_resultado/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_06_protocolo_e_execution_result/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_07_comandos_atomicos/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_10_contexto_e_container/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_16_bugfix_use_case_lifecycle/TESTS.md
  - specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_17_bugfix_cli_emissao_e_quoting/TESTS.md
  - docs/references/testing.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-implementation/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
allowed_existing_files:
  - tests/test_main.py
  - tests/app/error_handling/test_error_handling.py
  - tests/app/results/models/test_result_models.py
  - tests/app/state/test_state_models.py
  - tests/app/test_context_and_container.py
  - tests/app/base/test_use_case_and_orchestrator.py
  - tests/app/base/test_use_case_lifecycle_bugfixes.py
  - tests/cli/test_models_and_formatters.py
  - tests/cli/test_router.py
  - tests/cli/test_cli_bugfixes.py
fast_track: false
---

# Task 20: Reorganização Completa do Espelhamento da Suíte `tests/` e Padronização de `test_files` (`R3`, `R4`)

## 1. Objetivo
Restaurar o espelhamento estrito **1:1 por módulo e subpacote** entre `tests/` e toda a árvore `src/py_sdd_toolkit/`, atendendo `docs/references/testing.md`, os itens `R3` e `R4` do [REVIEW.md](../../REVIEW.md) e eliminando os demais desalinhamentos de subpacote em `app/` e `cli/`, consolidar os arquivos temporários de bugfix das Tasks 16 e 17 em seus destinos definitivos e **padronizar o frontmatter de todos os `TESTS.md`** (e das referências/skills SDD) para o campo uniforme `test_files` (`- path` / `hash`), independentemente de a task ter 1 ou vários arquivos de teste. Executa por último (após `00_01_18_refactor_arquitetura_e_simplicidade` e `00_01_19_docs_referencia_testes`) com **autorização humana explícita** para reorganizar os arquivos de teste preservando 100% das asserções:
- **`app/enums.py` (extração de `ResultStatus` e `ActionActor` após `R1` da Task 18):**
  - Extrair as asserções de `ResultStatus` de `tests/app/error_handling/test_error_handling.py` (Task 01) e `test_action_actor_exposes_exact_canonical_members` de `tests/app/results/models/test_result_models.py` (Task 05) para `tests/app/test_enums.py`, mantendo os demais testes em seus arquivos originais e validando também os reexports públicos (`app.results.status.ResultStatus` e `app.results.models.next_action.ActionActor`).
- **`app/state/` vs. `app/state/models/` (alinhamento com `app/results/models/`):**
  - Separar `tests/app/state/test_state_models.py` (Task 03) em `tests/app/state/test_base.py` (`app/state/base.py`, fachadas e isolamento AST) e `tests/app/state/models/test_state_models.py` (`WorkflowContext`, `StateSnapshot` e fachada `app.state.models.__all__`), removendo `tests/app/state/test_state_models.py`.
- **`app/base/orchestrator.py` vs. `app/base/use_case/` + consolidação da Task 16 (`B2`, `B3`):**
  - Separar `tests/app/base/test_use_case_and_orchestrator.py` (Task 08) em `tests/app/base/test_orchestrator.py` (`BaseOrchestrator`) e `tests/app/base/use_case/test_use_case.py` (`BaseUseCase` e colaboradores de `app/base/use_case/`).
  - Migrar os 6 testes de ciclo de vida e propagação de estado (`B2` e `B3`) de `tests/app/base/test_use_case_lifecycle_bugfixes.py` (Task 16) para `tests/app/base/use_case/test_use_case.py`.
  - Remover `tests/app/base/test_use_case_and_orchestrator.py` e `tests/app/base/test_use_case_lifecycle_bugfixes.py` após validar migração 100% integral.
- **`R4` — `app/context.py` vs. `app/base/container.py` (divisão da Task 10):**
  - Dividir `tests/app/test_context_and_container.py` em `tests/app/test_context.py` (`AppConfig`, `SharedContext` e fachada `app.__all__`) e `tests/app/base/test_container.py` (`BaseContainer`, integração com `ActionDescriptor.orchestrator_factory` e fachada `app.base.__all__` + reexport de `BaseContainer` em `app.__all__`), removendo `tests/app/test_context_and_container.py`.
- **`cli/models.py`, `cli/utils/`, `cli/formatters/` e `cli/parser/` + consolidação de `B4` da Task 17:**
  - Dividir `tests/cli/test_models_and_formatters.py` (Task 11) por módulo/subpacote em `tests/cli/test_models.py`, `tests/cli/utils/test_utils.py`, `tests/cli/formatters/test_formatters.py` e `tests/cli/parser/test_parser.py`, removendo `tests/cli/test_models_and_formatters.py`.
  - Migrar os 3 testes de quoting de comandos agente (`B4` — `NextActionFormatter._format_agent_command()`) de `tests/cli/test_cli_bugfixes.py` (Task 17) para `tests/cli/formatters/test_formatters.py`.
- **`cli/router/` e seus 4 subpacotes (`streams/`, `parsers/`, `emitters/`, `dispatchers/`) + consolidação de `B1` da Task 17:**
  - Dividir `tests/cli/test_router.py` (Task 12) em `tests/cli/router/streams/test_streams.py`, `tests/cli/router/parsers/test_parsers.py`, `tests/cli/router/emitters/test_emitters.py`, `tests/cli/router/dispatchers/test_dispatchers.py` e `tests/cli/router/test_router.py`.
  - Migrar os 3 testes de emissão de erros da CLI (`B1`) de `tests/cli/test_cli_bugfixes.py` (Task 17): o teste unitário de `CliResultEmitter` para `tests/cli/router/emitters/test_emitters.py` e os 2 testes de integração via `CliRouterFactory`/`CliRouter` para `tests/cli/router/test_router.py`.
  - Remover `tests/cli/test_router.py` e `tests/cli/test_cli_bugfixes.py` após validar migração 100% integral.
- **`R3` — `app/bootstrap.py`, `cli/runner/` e `main.py` (divisão da Task 13):**
  - Extrair os testes unitários, fachada e fronteiras de `app/bootstrap.py` (`SharedContextFactory`) de `tests/test_main.py` para `tests/app/test_bootstrap.py`.
  - Extrair os testes unitários, protocolos, thin `__call__`, fachadas e fronteiras de `cli/runner/` para `tests/cli/runner/test_runner.py`.
  - Manter em `tests/test_main.py` exclusivamente os testes de integração, contrato e verificação AST do entrypoint `src/py_sdd_toolkit/main.py`.
- **Padronização uniforme para `test_files` em todos os 15 `TESTS.md`, referência de testes e skills SDD:**
  - Substituir os campos escalares `test_file` e `test_hash` pelo campo único `test_files` (lista de `{path, hash}`) em **todos os 15 `TESTS.md`** da spec (`01` a `13`, `16` e `17`), registrando o `sha256sum` exato de **todos** os arquivos de teste de cada task (mesmo quando houver apenas 1 arquivo) e mantendo nota objetiva de rastreabilidade nos `TESTS.md` cujos arquivos foram reorganizados por esta Task 20.
  - Nas Tasks `02`, `04`, `06`, `07` e `09`, os arquivos `.py` em `tests/` permanecem **100% intocados** (mesmo conteúdo e mesmo `sha256sum`); altera-se apenas o formato do frontmatter de seus `TESTS.md` para `test_files`.
  - Alinhar `docs/references/testing.md`, `.agents/skills/sdd-tdd/SKILL.md`, `.agents/skills/sdd-implementation/SKILL.md` e `.agents/skills/sdd-refactor/SKILL.md` ao padrão único `test_files` (`- path` / `hash`).

> **Autorização e guarda de integridade:** esta task possui autorização humana explícita para mover/dividir/consolidar os 10 arquivos de teste listados em `allowed_existing_files` e padronizar/reancorar o frontmatter `test_files` nos 15 `TESTS.md`, em `docs/references/testing.md` e nas 3 skills SDD listadas em `allowed_wiring_files`. É estritamente **proibido** alterar qualquer arquivo em `src/`, apagar/enfraquecer asserções ou modificar os 5 arquivos `.py` de teste já espelhados (Tasks 02, 04, 06, 07 e 09).

## 2. Dependências Prévias
- `00_01_18_refactor_arquitetura_e_simplicidade` (garante que `sdd-refactor` valide todos os hashes originais antes da reorganização física dos arquivos de teste e cria `app/enums.py`).
- `00_01_19_docs_referencia_testes` (referência de testes já atualizada).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `tests/app/error_handling/test_error_handling.py:20-55` — teste combinado de `ResultStatus` e `ErrorCode` (Task 01).
- `tests/app/results/models/test_result_models.py:44-54` — teste de `ActionActor` (Task 05).
- `tests/app/state/test_state_models.py:35-227` — testes de `app/state/base.py` e `app/state/models/` (Task 03).
- `tests/app/base/test_use_case_and_orchestrator.py:149-858` — testes de `BaseOrchestrator` e `app/base/use_case/` (Task 08).
- `tests/app/base/test_use_case_lifecycle_bugfixes.py:95-407` — 6 testes de bugfix da Task 16 (`B2` e `B3` de `app/base/use_case/`).
- `tests/app/test_context_and_container.py:105-301` — testes de `AppConfig`/`SharedContext` (`app/context.py`) e `BaseContainer` (`app/base/container.py`) (Task 10).
- `tests/cli/test_models_and_formatters.py:140-641` — testes de `cli/models.py`, `cli/utils/`, `cli/formatters/` e `cli/parser/` (Task 11).
- `tests/cli/test_router.py:318-1092` — testes de `cli/router/` e subpacotes `streams/`, `parsers/`, `emitters/` e `dispatchers/` (Task 12).
- `tests/cli/test_cli_bugfixes.py:183-412` — 6 testes de bugfix da Task 17 (`B1` de `cli/router/emitters/` e `cli/router/`, e `B4` de `cli/formatters/`).
- `tests/test_main.py:124-604` — testes de `SharedContextFactory` (`app/bootstrap.py`, `124-147`), `cli/runner/` (`149-393,495-604`) e `main.py` (`395-493,543-604`) (Task 13).
- `specs/00_proj_bootstrap/00_01_contratos_cli/tasks/*/TESTS.md` — todos os 15 `TESTS.md` da spec a migrar para o frontmatter uniforme `test_files`.
- `docs/references/testing.md:7-31,62-64` — regra de espelhamento `tests/` vs. `src/py_sdd_toolkit/` e trava SHA-256.
- `.agents/skills/sdd-tdd/SKILL.md:34-61`, `.agents/skills/sdd-implementation/SKILL.md:24-50` e `.agents/skills/sdd-refactor/SKILL.md:19,36` — contrato do frontmatter `TESTS.md` nas skills SDD.

## 4. Escopo de Criação/Alteração da Task

```text
tests/
├── test_main.py                                    # [A] Mantém apenas testes de integração e
│                                                   #     verificação AST de main.py (R3)
├── app/
│   ├── test_bootstrap.py                           # [C] Testes de SharedContextFactory, fachada
│   │                                               #     e fronteiras de app/bootstrap.py (R3)
│   ├── test_context.py                             # [C] Testes de AppConfig, SharedContext e
│   │                                               #     fachada app.__all__ (R4)
│   ├── test_context_and_container.py               # [R] Removido após migração integral (R4)
│   ├── test_enums.py                               # [C] Testes de ResultStatus e ActionActor
│   │                                               #     (app/enums.py + reexports)
│   ├── base/
│   │   ├── test_container.py                       # [C] Testes de BaseContainer, ActionDescriptor
│   │   │                                           #     e fachadas app.base / app (R4)
│   │   ├── test_orchestrator.py                    # [C] Testes de BaseOrchestrator e fachada
│   │   ├── test_use_case_and_orchestrator.py       # [R] Removido após divisão (Task 08)
│   │   ├── test_use_case_lifecycle_bugfixes.py     # [R] Removido após migração (Task 16)
│   │   └── use_case/
│   │       └── test_use_case.py                    # [C] Testes de BaseUseCase, colaboradores e
│   │                                               #     os 6 testes de B2/B3 (Tasks 08 e 16)
│   ├── error_handling/
│   │   └── test_error_handling.py                  # [A] Mantém ErrorCode e demais 5 testes
│   │                                               #     (ResultStatus movido para test_enums.py)
│   ├── results/
│   │   └── models/
│   │       └── test_result_models.py               # [A] Mantém WarningItem, NextAction e fachada
│   │                                               #     (ActionActor movido para test_enums.py)
│   └── state/
│       ├── test_base.py                            # [C] Testes de AbstractState/NeutralState,
│       │                                           #     fachadas e isolamento AST de app/state/
│       ├── test_state_models.py                    # [R] Removido após divisão (Task 03)
│       └── models/
│           └── test_state_models.py                # [C] Testes de StateSnapshot, WorkflowContext
│                                                   #     e fachada app.state.models
└── cli/
    ├── test_cli_bugfixes.py                        # [R] Removido após migração (Task 17)
    ├── test_models.py                              # [C] Testes de CliMode, STATUS_TO_EXIT_CODE,
    │                                               #     fachada cli.__all__ e fronteiras AST
    ├── test_models_and_formatters.py               # [R] Removido após divisão (Task 11)
    ├── test_router.py                              # [R] Removido após divisão (Task 12)
    ├── formatters/
    │   └── test_formatters.py                      # [C] Testes de cli/formatters/ + 3 testes de
    │                                               #     B4 (Tasks 11 e 17)
    ├── parser/
    │   └── test_parser.py                          # [C] Testes de cli/parser/ e fachada
    ├── router/
    │   ├── test_router.py                          # [C] Testes de CliActionExecutor, CliRouter,
    │   │                                           #     CliRouterFactory, 2 testes B1, protocolos
    │   │                                           #     e fronteiras AST de cli/router/
    │   ├── dispatchers/
    │   │   └── test_dispatchers.py                 # [C] Testes de Human/AgentModeDispatcher
    │   ├── emitters/
    │   │   └── test_emitters.py                    # [C] Testes de map_application_error e
    │   │                                           #     CliResultEmitter + 1 teste B1
    │   ├── parsers/
    │   │   └── test_parsers.py                     # [C] Testes de Human/AgentArgvParser
    │   └── streams/
    │       └── test_streams.py                     # [C] Testes de CliIO, Null Objects,
    │                                               #     resolvers de stdin e writers de saída
    ├── runner/
    │   └── test_runner.py                          # [C] Testes unitários, protocolos, thin
    │                                               #     __call__, fachadas e fronteiras de
    │                                               #     cli/runner/ (R3)
    └── utils/
        └── test_utils.py                           # [C] Testes de cli/utils/ e fachada

specs/00_proj_bootstrap/00_01_contratos_cli/tasks/
├── 00_01_01_gestao_de_erros/TESTS.md                     # [A] Migra para test_files (error_handling + enums)
├── 00_01_02_skill_registry/TESTS.md                      # [A] Migra frontmatter para test_files (hash intacto)
├── 00_01_03_modelos_e_contexto_estado/TESTS.md           # [A] Migra para test_files (state/base + state/models)
├── 00_01_04_estados_abstratos_e_validador/TESTS.md       # [A] Migra frontmatter para test_files (hash intacto)
├── 00_01_05_modelos_resultado/TESTS.md                   # [A] Migra para test_files (result_models + enums)
├── 00_01_06_protocolo_e_execution_result/TESTS.md        # [A] Migra frontmatter para test_files (hash intacto)
├── 00_01_07_comandos_atomicos/TESTS.md                   # [A] Migra frontmatter para test_files (hash intacto)
├── 00_01_08_ciclo_de_vida_app/TESTS.md                   # [A] Migra para test_files (orchestrator + use_case)
├── 00_01_09_action_registry/TESTS.md                     # [A] Migra frontmatter para test_files (hash intacto)
├── 00_01_10_contexto_e_container/TESTS.md                # [A] Migra para test_files (context + container, R4)
├── 00_01_11_cli_models_e_formatter/TESTS.md              # [A] Migra para test_files (models/utils/formatters/parser)
├── 00_01_12_cli_router/TESTS.md                          # [A] Migra para test_files (router + 4 subpacotes)
├── 00_01_13_main_composition_root/TESTS.md               # [A] Migra para test_files (bootstrap + runner + main, R3)
├── 00_01_16_bugfix_use_case_lifecycle/TESTS.md           # [A] Migra para test_files (use_case/test_use_case)
└── 00_01_17_bugfix_cli_emissao_e_quoting/TESTS.md        # [A] Migra para test_files (emitters + router + formatters)

docs/references/
└── testing.md                                      # [A] Atualiza trava SHA-256 para test_files

.agents/skills/
├── sdd-tdd/SKILL.md                                # [A] Adota frontmatter test_files (- path / hash)
├── sdd-implementation/SKILL.md                     # [A] Valida todos os itens de test_files via sha256sum
└── sdd-refactor/SKILL.md                           # [A] Valida todos os itens de test_files via sha256sum
```

Os 10 arquivos de teste listados em `allowed_existing_files` e os 19 arquivos de governança/documentação listados em `allowed_wiring_files` (15 `TESTS.md`, `docs/references/testing.md` e 3 skills SDD) são alterados exclusivamente mediante autorização humana expressa na aprovação desta task, sem alterar lógica de produção nem enfraquecer testes. Os 5 arquivos `.py` já espelhados (`tests/app/commands/test_commands.py`, `tests/app/registry/actions/test_action_registry.py`, `tests/app/registry/skills/test_skill_registry.py`, `tests/app/results/test_execution_result.py` e `tests/app/state/test_state_validator_port.py`) permanecem **intocados** (mesmo `sha256sum`), apenas migrando o frontmatter de seus `TESTS.md` para o padrão único `test_files`. Cada novo arquivo de teste deve manter seus próprios *doubles*/helpers privados locais (sem depender de imports entre módulos de `tests/`).

## 5. Contratos e Snippets de Referência

### Padrão Único de Frontmatter para Todos os `TESTS.md` (`test_files`)
Todo `TESTS.md` — possua 1 ou múltiplos arquivos de teste — passa a usar exclusivamente o campo `test_files` (sem `test_file` nem `test_hash` escalares), registrando o `path` relativo e o `hash` (`sha256sum`) exato de **todos** os arquivos da task:

```yaml
# Caso com 1 arquivo (ex.: Tasks 02, 04, 06, 07, 09 e 16)
---
approved: true
implemented: true
test_files:
  - path: "tests/app/commands/test_commands.py"
    hash: "<sha256_hex>"
---

# Caso com múltiplos arquivos (ex.: Tasks 01, 03, 05, 08, 10, 11, 12, 13 e 17)
---
approved: true
implemented: true
test_files:
  - path: "tests/app/test_bootstrap.py"
    hash: "<sha256_hex_1>"
  - path: "tests/cli/runner/test_runner.py"
    hash: "<sha256_hex_2>"
  - path: "tests/test_main.py"
    hash: "<sha256_hex_3>"
---
```

Em `sdd-tdd` (Passo A, antes da criação dos arquivos), o frontmatter inicial passa a ser:
```yaml
---
approved: false
implemented: false
test_files: []
---
```

### Mapa Completo de Migração de Testes (Preservação 1:1 de Casos e Asserções)

- **De `tests/app/error_handling/test_error_handling.py` (6 testes — Task 01) e `tests/app/results/models/test_result_models.py` (6 testes — Task 05):**
  - -> `tests/app/test_enums.py` *(2 testes — `app/enums.py`)*:
    1. `test_result_status_exposes_exact_canonical_members` *(fatia `ResultStatus` do teste 1 da Task 01 + verificação de identidade `app.results.status.ResultStatus is ResultStatus`)*
    2. `test_action_actor_exposes_exact_canonical_members` *(teste 2 da Task 05 + verificação de identidade `app.results.models.next_action.ActionActor is ActionActor`)*
  - -> `tests/app/error_handling/test_error_handling.py` *(6 testes)*:
    1. `test_error_code_catalog_is_exact` *(fatia `ErrorCode` do teste 1 da Task 01)*
    2. Demais 5 testes originais preservados inalterados.
  - -> `tests/app/results/models/test_result_models.py` *(5 testes)*:
    1. Os 5 testes originais de `WarningItem`, `NextAction` e fachadas preservados inalterados.

- **De `tests/app/state/test_state_models.py` (7 testes — Task 03):**
  - -> `tests/app/state/test_base.py` *(3 testes)*:
    1. `test_abstract_state_hierarchy_cannot_be_instantiated_directly`
    2. `test_neutral_state_produces_typed_neutral_snapshot`
    3. `test_state_public_facades_and_layer_isolation` *(fatia `state_pkg.__all__`, `app_pkg.__all__` e verificação AST de isolamento de `app/state/` do teste 7)*
  - -> `tests/app/state/models/test_state_models.py` *(5 testes)*:
    1. `test_state_snapshot_accepts_typed_states_and_rejects_raw_strings_or_mismatched_types`
    2. `test_state_snapshot_enforces_neutral_invariant`
    3. `test_workflow_context_defaults_partial_values_and_dto_immutability`
    4. `test_models_serialize_deterministically_to_canonical_json`
    5. `test_state_models_public_facade_exports_contracts` *(fatia `state_models_pkg.__all__` do teste 7)*

- **De `tests/app/base/test_use_case_and_orchestrator.py` (17 testes — Task 08) e `tests/app/base/test_use_case_lifecycle_bugfixes.py` (6 testes — Task 16):**
  - -> `tests/app/base/test_orchestrator.py` *(3 testes)*:
    1. `test_base_orchestrator_enforces_abstract_contract` *(fatia `BaseOrchestrator` / `_OrchestratorMissingFactory` do teste 1 da Task 08)*
    2. `test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state`
    3. `test_base_facade_exports_orchestrator_preserving_app_exports` *(fatia `BaseOrchestrator` em `base_pkg.__all__` e `app_pkg.__all__` do teste 17 da Task 08)*
  - -> `tests/app/base/use_case/test_use_case.py` *(22 testes = 16 da Task 08 + 6 de `B2`/`B3` da Task 16)*:
    1. `test_base_use_case_enforces_abstract_contract` *(fatia `BaseUseCase` / `_UseCaseMissingAction` / `_UseCaseMissingExecute` do teste 1 da Task 08)*
    2. `test_use_case_call_delegates_to_run`
    3. `test_use_case_neutral_state_executes_without_validator_and_resolves_context`
    4. `test_use_case_non_neutral_state_fails_when_state_validator_is_missing`
    5. `test_use_case_two_phase_state_validation_enforces_corrupted_before_blocked_and_uses_evaluated_snapshot`
    6. `test_command_executor_and_use_case_rollback_reversible_commands_in_lifo_order_idempotently`
    7. `test_rollback_records_warning_for_irreversible_command_and_continues_unwinding`
    8. `test_rollback_records_warning_for_undo_exception_and_continues_unwinding`
    9. `test_use_case_translates_application_errors_preserving_status_metadata_and_warnings`
    10. `test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging`
    11. `test_use_case_logger_factory_configures_stderr_null_propagate_and_avoids_duplicate_handlers`
    12. `test_use_case_logger_factory_rejects_unsupported_logger_type`
    13. `test_next_action_validator_accepts_none_unconfigured_registries_and_valid_next_action`
    14. `test_next_action_validation_failure_on_success_triggers_rollback_and_returns_blocked`
    15. `test_next_action_validation_runs_on_application_error_next_action`
    16. `test_use_case_public_facades_export_all_contracts_and_preserve_app_exports` *(fatia `use_case_pkg.__all__`, `base_pkg.__all__` e `app_pkg.__all__` do teste 17 da Task 08)*
    17. `test_resolve_context_application_errors_are_translated_to_execution_result` *(Task 16 — `B2`)*
    18. `test_resolve_context_unexpected_exception_returns_internal_error_with_logging` *(Task 16 — `B2`)*
    19. `test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot` *(Task 16 — `B3`)*
    20. `test_phase1_corrupted_error_keeps_initial_state_snapshot_and_skips_callback` *(Task 16 — `B3`)*
    21. `test_state_precondition_validator_preserves_backward_compatibility_without_callback` *(Task 16 — `B3`)*
    22. `test_phase2_refined_state_overrides_phase1_snapshot_on_success` *(Task 16 — `B3`)*

- **De `tests/app/test_context_and_container.py` (6 testes — Task 10, `R4`):**
  - -> `tests/app/test_context.py` *(4 testes)*:
    1. `test_app_config_validates_coerces_path_sets_default_debug_and_enforces_immutability`
    2. `test_shared_context_defaults_aggregates_dependencies_and_enforces_immutability`
    3. `test_shared_context_instances_are_isolated_without_global_state`
    4. `test_app_facade_exports_context_preserving_existing_app_exports` *(fatia `AppConfig` e `SharedContext` em `app.__all__` + preservação dos exports existentes de `app.__all__`)*
  - -> `tests/app/base/test_container.py` *(3 testes)*:
    1. `test_base_container_enforces_abstract_contract_and_builds_typed_orchestrator`
    2. `test_action_descriptor_orchestrator_factory_integrates_with_shared_context_and_container`
    3. `test_base_facade_exports_container_preserving_existing_base_and_app_exports` *(fatia `BaseContainer` em `app.base.__all__` **e** em `app.__all__` + preservação dos exports existentes de `app.base.__all__`)*

- **De `tests/cli/test_models_and_formatters.py` (16 testes — Task 11) e fatia `B4` de `tests/cli/test_cli_bugfixes.py` (3 testes — Task 17):**
  - -> `tests/cli/test_models.py` *(2 testes)*:
    1. `test_cli_mode_and_status_to_exit_code_are_immutable_and_exhaustive`
    2. `test_cli_models_facade_exports_and_cli_layer_boundaries` *(fatia `CliMode`/`STATUS_TO_EXIT_CODE` em `cli.__all__` + verificação AST de toda a camada `cli/` sem importar `py_sdd_toolkit.services` do teste 16)*
  - -> `tests/cli/utils/test_utils.py` *(5 testes)*:
    1. `test_resolve_exit_code_maps_all_result_statuses`
    2. `test_params_to_cli_flags_formats_sorted_flags_booleans_and_none`
    3. `test_params_to_cli_flags_repeats_sequences_and_quotes_special_values`
    4. `test_serialize_json_normalizes_pydantic_models_preserves_utf8_and_sorts_keys`
    5. `test_cli_utils_public_facade_exports_all_contracts` *(fatia `utils_pkg.__all__` e reexports em `cli.__all__` do teste 16)*
  - -> `tests/cli/formatters/test_formatters.py` *(12 testes = 9 da Task 11 + 3 de `B4` da Task 17)*:
    1. `test_next_action_formatter_formats_human_mode_with_and_without_params_and_skill`
    2. `test_next_action_formatter_formats_agent_mode_with_sorted_json_input`
    3. `test_next_action_formatter_preserves_literal_command_for_external_actions`
    4. `test_next_action_formatter_agent_command_quotes_single_quote_safely` *(Task 17 — `B4`)*
    5. `test_next_action_formatter_agent_command_neutralizes_shell_metacharacters` *(Task 17 — `B4`)*
    6. `test_next_action_formatter_agent_command_preserves_canonical_format_for_plain_payloads` *(Task 17 — `B4`)*
    7. `test_json_result_formatter_builds_ten_key_aci_envelope_across_statuses`
    8. `test_json_result_formatter_adapts_next_action_by_mode_and_handles_none`
    9. `test_json_result_formatter_accepts_custom_result_protocol_and_next_action_formatter`
    10. `test_human_result_formatter_renders_minimal_and_complete_results`
    11. `test_human_result_formatter_omits_skill_suffix_when_absent_and_uses_injected_formatter`
    12. `test_cli_formatters_public_facade_exports_all_contracts` *(fatia `formatters_pkg.__all__` e reexports em `cli.__all__` do teste 16)*
  - -> `tests/cli/parser/test_parser.py` *(3 testes)*:
    1. `test_cli_human_command_binding_defaults_custom_callables_and_immutability`
    2. `test_cli_agent_command_binding_defaults_custom_callables_and_immutability`
    3. `test_cli_parser_public_facade_exports_all_contracts` *(fatia `parser_pkg.__all__` e reexports em `cli.__all__` do teste 16)*

- **De `tests/cli/test_router.py` (17 testes — Task 12) e fatia `B1` de `tests/cli/test_cli_bugfixes.py` (3 testes — Task 17):**
  - -> `tests/cli/router/streams/test_streams.py` *(3 testes)*:
    1. `test_cli_io_defaults_and_null_objects_isolate_streams`
    2. `test_stdin_resolvers_passthrough_and_agent_precedence`
    3. `test_stream_writers_route_output_to_stdout_stderr_or_noop`
  - -> `tests/cli/router/parsers/test_parsers.py` *(3 testes)*:
    1. `test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position`
    2. `test_agent_argv_parser_parses_schema_and_action_invocations`
    3. `test_agent_argv_parser_rejects_invalid_invocations_and_flags`
  - -> `tests/cli/router/emitters/test_emitters.py` *(3 testes = 2 da Task 12 + 1 de `B1` da Task 17)*:
    1. `test_map_application_error_preserves_status_metadata_and_next_action`
    2. `test_cli_result_emitter_composes_formatters_writers_and_renderer_override`
    3. `test_cli_result_emitter_routes_non_ok_results_to_error_formatter_and_writer` *(Task 17 — `B1`)*
  - -> `tests/cli/router/dispatchers/test_dispatchers.py` *(5 testes)*:
    1. `test_human_mode_dispatcher_executes_with_custom_and_default_bindings`
    2. `test_human_mode_dispatcher_supports_json_mode_and_error_streams`
    3. `test_agent_mode_dispatcher_serves_input_schema_in_both_syntaxes`
    4. `test_agent_mode_dispatcher_executes_from_flag_stdin_and_default_payload`
    5. `test_agent_mode_dispatcher_maps_all_application_errors_to_json_stdout`
  - -> `tests/cli/router/test_router.py` *(6 testes = 4 da Task 12 + 2 de `B1` da Task 17)*:
    1. `test_cli_action_executor_runs_pipeline_exposes_schema_and_propagates_errors`
    2. `test_cli_router_dispatches_by_registry_supports_custom_dispatcher_and_rejects_unknown_mode`
    3. `test_cli_router_factory_wires_shared_registry_across_human_and_agent_modes`
    4. `test_human_text_mode_writes_use_case_error_results_to_stderr_ignoring_custom_render` *(Task 17 — `B1`)*
    5. `test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors` *(Task 17 — `B1`)*
    6. `test_cli_router_protocols_inheritance_thin_call_and_facade_boundaries` *(preserva integralmente protocolos, herança MRO, fachadas de `streams`/`parsers`/`emitters`/`dispatchers`/`router`/`cli` e verificação AST de `cli/router/`)*

- **De `tests/test_main.py` (16 testes — Task 13, `R3`):**
  - -> `tests/app/test_bootstrap.py` *(2 testes)*:
    1. `test_shared_context_factory_creates_isolated_context_per_invocation`
    2. `test_bootstrap_facade_and_layer_boundaries` *(fatia `SharedContextFactory`/`app/bootstrap.py` do teste 16)*
  - -> `tests/cli/runner/test_runner.py` *(11 testes)*:
    1. `test_build_human_io_and_build_agent_io_bind_process_streams`
    2. `test_cli_mode_spec_and_default_mode_specs_are_immutable`
    3. `test_bootstrap_error_handler_emits_json_stdout_and_traceback_stderr`
    4. `test_bootstrap_error_handler_emits_human_error_in_stderr_for_text_mode`
    5. `test_cli_runner_resolves_argv_and_dispatches_with_fresh_io_and_router`
    6. `test_cli_runner_forwards_bootstrap_and_dispatch_exceptions_to_error_handler`
    7. `test_cli_runner_factory_creates_default_runners_and_supports_custom_mode_specs`
    8. `test_cli_runner_factory_rejects_unregistered_mode_with_blocked_error`
    9. `test_cli_runner_factory_fails_when_custom_context_omits_action_registry`
    10. `test_runner_protocols_and_thin_call_delegation`
    11. `test_runner_facades_and_layer_boundaries` *(fatia `cli/runner/` e `cli.__all__` do teste 16)*
  - -> `tests/test_main.py` *(5 testes)*:
    1. `test_main_human_text_mode_writes_error_to_stderr`
    2. `test_main_human_json_mode_and_sys_argv_fallback_emit_json_stdout`
    3. `test_main_agent_emits_json_stdout_without_blocking_stdin`
    4. `test_main_entrypoints_handle_unexpected_bootstrap_failure`
    5. `test_main_entrypoint_structure_and_layer_boundaries` *(fatia `main.py` do teste 16)*

## 6. Critérios Objetivos de Conclusão
1. **Espelhamento 1:1 completo em `app/`:** `app/enums.py`, `app/context.py`, `app/bootstrap.py`, `app/base/container.py`, `app/base/orchestrator.py`, `app/base/use_case/`, `app/state/base.py`, `app/state/models/` e todos os demais subpacotes de `app/` possuem arquivos correspondentes exatamente em `tests/app/...`; os arquivos mistos/temporários `tests/app/test_context_and_container.py`, `tests/app/state/test_state_models.py`, `tests/app/base/test_use_case_and_orchestrator.py` e `tests/app/base/test_use_case_lifecycle_bugfixes.py` foram removidos após migração 100% integral.
2. **Espelhamento 1:1 completo em `cli/` e `main.py`:** `cli/models.py`, `cli/utils/`, `cli/formatters/`, `cli/parser/`, `cli/router/` (incluindo `streams/`, `parsers/`, `emitters/` e `dispatchers/`), `cli/runner/` e `main.py` possuem arquivos correspondentes exatamente em `tests/cli/...` e `tests/test_main.py`; os arquivos mistos/temporários `tests/cli/test_models_and_formatters.py`, `tests/cli/test_router.py` e `tests/cli/test_cli_bugfixes.py` foram removidos após migração 100% integral.
3. **Preservação integral das asserções:** 100% das asserções originais das Tasks 01, 03, 05, 08, 10, 11, 12, 13, 16 e 17 foram preservadas sem remoção ou enfraquecimento (incluindo a verificação de `BaseContainer in app.__all__` no split de `R4`); os 5 arquivos `.py` de teste das Tasks 02, 04, 06, 07 e 09 permanecem com conteúdo e `sha256sum` intocados.
4. **Padronização uniforme de `test_files`:** todos os 15 `TESTS.md` da spec utilizam exclusivamente `test_files` (lista de `{path, hash}`, sem `test_file`/`test_hash` escalares) com o `sha256sum` exato de **todos** os arquivos de teste da respectiva task; `docs/references/testing.md`, `.agents/skills/sdd-tdd/SKILL.md`, `.agents/skills/sdd-implementation/SKILL.md` e `.agents/skills/sdd-refactor/SKILL.md` estão alinhados ao padrão único `test_files`.
5. **Isolamento de produção:** nenhum arquivo em `src/` foi alterado (`git diff -- src/` vazio).
6. **Qualidade e contagem verde:** o número total de testes coletados pelo `pytest` é igual ou superior ao baseline anterior (com a divisão das asserções de fachada/catálogo por camada), `SDD_TEST_CMD` retorna 100% verde e `SDD_CHECK_CMD` (`ruff` + `mypy --strict`) retorna limpo.
