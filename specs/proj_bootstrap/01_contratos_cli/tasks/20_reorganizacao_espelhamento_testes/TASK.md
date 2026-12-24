---
approved: false
implemented: false
task_type: config
requires_tests: false
spec_version: 9
depends_on:
  - 18_refactor_arquitetura_e_simplicidade
  - 19_docs_referencia_testes
allowed_wiring_files:
  - specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/16_bugfix_use_case_lifecycle/TESTS.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/17_bugfix_cli_emissao_e_quoting/TESTS.md
allowed_existing_files:
  - tests/test_main.py
  - tests/app/test_context_and_container.py
  - tests/app/base/test_use_case_and_orchestrator.py
  - tests/app/base/test_use_case_lifecycle_bugfixes.py
  - tests/cli/test_cli_bugfixes.py
  - tests/cli/test_models_and_formatters.py
  - tests/cli/test_router.py
fast_track: false
---

# Task 20: Reorganização do Espelhamento da Suíte `tests/` e Reancoragem de Hashes (`R3`, `R4`)

## 1. Objetivo
Restaurar o espelhamento estrito entre `tests/` e `src/py_sdd_toolkit/` exigido em `docs/references/testing.md` e apontado em `R3` e `R4` do [REVIEW.md](../../REVIEW.md), além de consolidar os testes temporários de bugfix das Tasks 16 e 17 nos arquivos definitivos das camadas `app/base/` e `cli/`, executando por último (após `18_refactor_arquitetura_e_simplicidade`) com **autorização humana explícita** para reorganizar os arquivos de teste preservando 100% das asserções e reancorar os hashes SHA-256 nos `TESTS.md` das Tasks 08, 10, 11, 12, 13, 16 e 17:
- **`R3` (dividir `tests/test_main.py` por camada):**
  - Extrair os testes unitários e de fronteira de `app/bootstrap.py` (`SharedContextFactory`) para `tests/app/test_bootstrap.py`.
  - Extrair os testes unitários, arquiteturais e de fachada do subpacote `cli/runner/` para `tests/cli/runner/test_runner.py`.
  - Manter em `tests/test_main.py` exclusivamente os testes de integração, contrato e verificação AST do entrypoint `src/py_sdd_toolkit/main.py`.
- **`R4` (dividir `tests/app/test_context_and_container.py` por subpacote):**
  - Manter os testes de `app/context.py` (`AppConfig`, `SharedContext` e fachada `app.__all__`) em `tests/app/test_context.py`.
  - Extrair os testes de `app/base/container.py` (`BaseContainer`, integração com `ActionDescriptor.orchestrator_factory` e fachada `app.base.__all__`) para `tests/app/base/test_container.py`.
  - Remover o arquivo misto `tests/app/test_context_and_container.py` após validar que 100% dos casos e asserções foram migrados integralmente.
- **Consolidação dos testes de bugfix da Task 16 (`tests/app/base/test_use_case_lifecycle_bugfixes.py`):**
  - Migrar os 6 testes de ciclo de vida e propagação de estado (`B2` e `B3` — `BaseUseCase` e `StatePreconditionValidator`) para `tests/app/base/test_use_case_and_orchestrator.py`.
  - Remover `tests/app/base/test_use_case_lifecycle_bugfixes.py` após validar que 100% dos 6 casos e asserções foram migrados integralmente.
- **Consolidação dos testes de bugfix da Task 17 (`tests/cli/test_cli_bugfixes.py`):**
  - Migrar os 3 testes de emissão de erros da CLI (`B1` — `CliResultEmitter` / `CliRouterFactory` / `HumanModeDispatcher` / `AgentModeDispatcher`) para `tests/cli/test_router.py`.
  - Migrar os 3 testes de quoting de comandos agente (`B4` — `NextActionFormatter._format_agent_command()`) para `tests/cli/test_models_and_formatters.py`.
  - Remover `tests/cli/test_cli_bugfixes.py` após validar que 100% dos 6 casos e asserções foram migrados integralmente.
- **Reancoragem auditável de integridade (`TESTS.md` das Tasks 08, 10, 11, 12, 13, 16 e 17):**
  - Atualizar o frontmatter e a referência de arquivos/hashes SHA-256 em `tasks/08_ciclo_de_vida_app/TESTS.md`, `tasks/10_contexto_e_container/TESTS.md`, `tasks/11_cli_models_e_formatter/TESTS.md`, `tasks/12_cli_router/TESTS.md`, `tasks/13_main_composition_root/TESTS.md`, `tasks/16_bugfix_use_case_lifecycle/TESTS.md` e `tasks/17_bugfix_cli_emissao_e_quoting/TESTS.md` com os caminhos finais e `sha256sum` exatos dos arquivos reorganizados, registrando nota objetiva de que a movimentação estrutural foi autorizada por esta Task 20 sem alterar ou enfraquecer nenhuma asserção.

> **Autorização e guarda de integridade:** esta task possui autorização humana explícita para mover/dividir/consolidar os arquivos de teste listados em `allowed_existing_files` e reancorar seus `test_hash` nos `TESTS.md` das Tasks 08, 10, 11, 12, 13, 16 e 17. É estritamente **proibido** alterar qualquer arquivo em `src/`, apagar/enfraquecer asserções ou modificar arquivos de teste de qualquer outra task.

## 2. Dependências Prévias
- `18_refactor_arquitetura_e_simplicidade` (garante que `sdd-refactor` valide todos os `test_hash` originais antes da reorganização física dos arquivos de teste).
- `19_docs_referencia_testes` (referência de testes já atualizada).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `tests/test_main.py:124-394,505-604` — testes de `SharedContextFactory` (`app/bootstrap.py`), `cli/runner/` e `main.py`.
- `tests/app/test_context_and_container.py:106-301` — testes de `AppConfig`/`SharedContext` (`app/context.py`) e `BaseContainer` (`app/base/container.py`).
- `tests/app/base/test_use_case_lifecycle_bugfixes.py` — 6 testes de bugfix da Task 16 (`B2` e `B3` de `app/base/use_case/`).
- `tests/app/base/test_use_case_and_orchestrator.py` — suíte da Task 08 (destino dos 6 testes de `B2` e `B3`).
- `tests/cli/test_cli_bugfixes.py:180-412` — 6 testes de bugfix da Task 17 (`B1` de `cli/router/` e `B4` de `cli/formatters/`).
- `tests/cli/test_models_and_formatters.py` — suíte da Task 11 (destino dos 3 testes de `B4`).
- `tests/cli/test_router.py` — suíte da Task 12 (destino dos 3 testes de `B1`).
- `specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 08.
- `specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 10.
- `specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 11.
- `specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 12.
- `specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 13.
- `specs/proj_bootstrap/01_contratos_cli/tasks/16_bugfix_use_case_lifecycle/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 16.
- `specs/proj_bootstrap/01_contratos_cli/tasks/17_bugfix_cli_emissao_e_quoting/TESTS.md:1-15` — registro de `test_file` e `test_hash` da Task 17.
- `docs/references/testing.md:7-31` — regra de espelhamento `tests/` vs `src/py_sdd_toolkit/`.

## 4. Escopo de Criação/Alteração da Task

```text
tests/
├── test_main.py                                    # [A] Mantém apenas testes de integração e
│                                                   #     verificação AST de main.py (R3)
├── app/
│   ├── test_context_and_container.py               # [R] Removido após migração integral (R4)
│   ├── test_context.py                             # [C] Testes de AppConfig, SharedContext e
│   │                                               #     fachada app.__all__ (R4)
│   ├── test_bootstrap.py                           # [C] Testes de SharedContextFactory,
│   │                                               #     fachada e fronteiras de bootstrap.py (R3)
│   └── base/
│       ├── test_container.py                       # [C] Testes de BaseContainer, integração
│       │                                           #     com ActionDescriptor e app.base (R4)
│       ├── test_use_case_and_orchestrator.py       # [A] Recebe os 6 testes de B2/B3 (Task 16)
│       └── test_use_case_lifecycle_bugfixes.py     # [R] Removido após migração integral (Task 16)
└── cli/
    ├── test_cli_bugfixes.py                        # [R] Removido após migração integral (Task 17)
    ├── test_models_and_formatters.py               # [A] Recebe os 3 testes de B4 (NextActionFormatter)
    ├── test_router.py                              # [A] Recebe os 3 testes de B1 (CliResultEmitter/router)
    └── runner/
        └── test_runner.py                          # [C] Testes unitários, protocolos, thin
                                                    #     __call__, fachadas e fronteiras de
                                                    #     cli/runner/ (R3)

specs/proj_bootstrap/01_contratos_cli/tasks/
├── 08_ciclo_de_vida_app/TESTS.md                   # [A] Reancora hash SHA-256 após migração de B2/B3
├── 10_contexto_e_container/TESTS.md                # [A] Reancora arquivos/hashes SHA-256 (R4)
├── 11_cli_models_e_formatter/TESTS.md              # [A] Reancora hash SHA-256 após migração de B4
├── 12_cli_router/TESTS.md                          # [A] Reancora hash SHA-256 após migração de B1
├── 13_main_composition_root/TESTS.md               # [A] Reancora arquivos/hashes SHA-256 (R3)
├── 16_bugfix_use_case_lifecycle/TESTS.md           # [A] Reancora destino final e hash SHA-256
└── 17_bugfix_cli_emissao_e_quoting/TESTS.md        # [A] Reancora destinos finais e hashes SHA-256
```

Os arquivos em `allowed_existing_files` (`tests/test_main.py`, `tests/app/test_context_and_container.py`, `tests/app/base/test_use_case_and_orchestrator.py`, `tests/app/base/test_use_case_lifecycle_bugfixes.py`, `tests/cli/test_cli_bugfixes.py`, `tests/cli/test_models_and_formatters.py` e `tests/cli/test_router.py`) e `allowed_wiring_files` (os sete `TESTS.md`) são alterados exclusivamente mediante autorização humana expressa na aprovação desta task, para reorganizar a estrutura de diretórios da suíte sem alterar lógica de produção nem enfraquecer testes.

## 5. Contratos e Snippets de Referência

### Mapa de Migração de Testes (Preservação 1:1 de Casos e Asserções)
- **De `tests/app/test_context_and_container.py` (6 testes):**
  - -> `tests/app/test_context.py`:
    1. `test_app_config_validates_coerces_path_sets_default_debug_and_enforces_immutability`
    2. `test_shared_context_defaults_aggregates_dependencies_and_enforces_immutability`
    3. `test_shared_context_instances_are_isolated_without_global_state`
    4. `test_app_facade_exports_context_preserving_existing_app_exports` *(fatia `app.__all__` do teste 6)*
  - -> `tests/app/base/test_container.py`:
    1. `test_base_container_enforces_abstract_contract_and_builds_typed_orchestrator`
    2. `test_action_descriptor_orchestrator_factory_integrates_with_shared_context_and_container`
    3. `test_base_facade_exports_container_preserving_existing_base_exports` *(fatia `app.base.__all__` do teste 6)*
- **De `tests/test_main.py` (16 testes):**
  - -> `tests/app/test_bootstrap.py`:
    1. `test_shared_context_factory_creates_isolated_context_per_invocation`
    2. `test_bootstrap_facade_and_layer_boundaries` *(fatia `SharedContextFactory`/`app/bootstrap.py` do teste 16)*
  - -> `tests/cli/runner/test_runner.py`:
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
    11. `test_runner_facades_and_layer_boundaries` *(fatia `cli/runner/` do teste 16)*
  - -> `tests/test_main.py`:
    1. `test_main_human_text_mode_writes_error_to_stderr`
    2. `test_main_human_json_mode_and_sys_argv_fallback_emit_json_stdout`
    3. `test_main_agent_emits_json_stdout_without_blocking_stdin`
    4. `test_main_entrypoints_handle_unexpected_bootstrap_failure`
    5. `test_main_entrypoint_structure_and_layer_boundaries` *(fatia `main.py` do teste 16)*
- **De `tests/app/base/test_use_case_lifecycle_bugfixes.py` (6 testes da Task 16):**
  - -> `tests/app/base/test_use_case_and_orchestrator.py` *(6 testes de `B2` e `B3` — ciclo de vida de `BaseUseCase` e `StatePreconditionValidator`)*:
    1. `test_resolve_context_application_errors_are_translated_to_execution_result`
    2. `test_resolve_context_unexpected_exception_returns_internal_error_with_logging`
    3. `test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot`
    4. `test_phase1_corrupted_error_keeps_initial_state_snapshot_and_skips_callback`
    5. `test_state_precondition_validator_preserves_backward_compatibility_without_callback`
    6. `test_phase2_refined_state_overrides_phase1_snapshot_on_success`
- **De `tests/cli/test_cli_bugfixes.py` (6 testes da Task 17):**
  - -> `tests/cli/test_router.py` *(3 testes de `B1` — emissão de erros na CLI)*:
    1. `test_cli_result_emitter_routes_non_ok_results_to_error_formatter_and_writer`
    2. `test_human_text_mode_writes_use_case_error_results_to_stderr_ignoring_custom_render`
    3. `test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors`
  - -> `tests/cli/test_models_and_formatters.py` *(3 testes de `B4` — quoting de comandos agente em `NextActionFormatter`)*:
    1. `test_next_action_formatter_agent_command_quotes_single_quote_safely`
    2. `test_next_action_formatter_agent_command_neutralizes_shell_metacharacters`
    3. `test_next_action_formatter_agent_command_preserves_canonical_format_for_plain_payloads`

## 6. Critérios Objetivos de Conclusão
1. (`R3`) `tests/app/test_bootstrap.py`, `tests/cli/runner/test_runner.py` e `tests/test_main.py` espelham exatamente `app/bootstrap.py`, `cli/runner/` e `main.py`, preservando 100% das asserções originais da Task 13 (nenhuma asserção removida ou enfraquecida).
2. (`R4`) `tests/app/test_context.py` e `tests/app/base/test_container.py` espelham exatamente `app/context.py` e `app/base/container.py`, `tests/app/test_context_and_container.py` foi removido e 100% das asserções originais da Task 10 foram preservadas.
3. (Task 16) Os 6 testes de `B2` e `B3` foram migrados para `tests/app/base/test_use_case_and_orchestrator.py`, `tests/app/base/test_use_case_lifecycle_bugfixes.py` foi removido e 100% das asserções originais das Tasks 08 e 16 foram preservadas.
4. (Task 17) Os 3 testes de `B1` foram migrados para `tests/cli/test_router.py`, os 3 testes de `B4` foram migrados para `tests/cli/test_models_and_formatters.py`, `tests/cli/test_cli_bugfixes.py` foi removido e 100% das asserções originais das Tasks 11, 12 e 17 foram preservadas.
5. Os arquivos `TESTS.md` das Tasks 08, 10, 11, 12, 13, 16 e 17 registram os novos caminhos e seus respectivos `sha256sum` atualizados com nota de rastreabilidade apontando para esta Task 20; todos os demais `TESTS.md` e arquivos de teste da spec permanecem com `test_hash` intactos.
6. Nenhum arquivo em `src/` foi alterado (`git diff -- src/` vazio).
7. O número total de testes coletados pelo `pytest` é igual ou superior ao baseline anterior (com a divisão das asserções de fachada/fronteira por camada), `SDD_TEST_CMD` retorna 100% verde e `SDD_CHECK_CMD` (`ruff` + `mypy --strict`) retorna limpo.
