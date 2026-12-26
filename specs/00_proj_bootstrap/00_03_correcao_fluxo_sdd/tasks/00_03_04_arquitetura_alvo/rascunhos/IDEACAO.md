---
status: draft
requires_ui_mock: false
---

# Ideação: Refatoração de `app/` para `application/`

## 1. Épico e Identificador
- Épico: `00_proj_bootstrap`
- Spec: `specs/00_proj_bootstrap/00_04_refatoracao_application/`
- Âncora: Fundação
- Interface visual (`requires_ui_mock`): `false`

## 2. Problema e Objetivo
A `00_02` definiu a arquitetura-alvo, e o código ainda usa a anterior. O objetivo é levar `src/` e `tests/` ao que está em `guidelines/project/architecture.md`, sem mudar o que a CLI faz. Precisa terminar antes do `init`, que distribui esse padrão a outros projetos.

## 3. O que já se sabe
- `app/` vira `application/`. Hoje `src/` só tem `app/` e `cli/`; `domain/`, `integrations/` e `utils/` nascem quando houver conteúdo.
- `BaseContainer` e `BaseOrchestrator` saem. `BaseComposer` monta as dependências e devolve o `BaseUseCase` pronto.
- As factories viram funções e `ResultProtocol` sai:

  | Hoje | Passa a ser | Arquivos em `src/` e `tests/` |
  |---|---|---|
  | `CliRunnerFactory` | `build_cli_runner()` | 4 e 1 |
  | `CliRouterFactory` | `build_cli_router()` | 4 e 1 |
  | `SharedContextFactory` | `build_shared_context()` | 3 e 2 |
  | `ExecutionResultFactory` | `ok_result()`, `blocked_result()`, `corrupted_result()` e `failed_result()` | 8 e 8 |
  | `ResultProtocol` | Sai. A `cli/` usa `ExecutionResult` direto | 10 e 7 |

- 25 dos 26 arquivos de teste importam `py_sdd_toolkit.app`. Mover e renomear é `refactor`, com os testes listados na `TASK.md`. Trocar contrato, como tirar `BaseOrchestrator`, é `task`, com os testes antigos listados.
- Os 294 marcadores `# sdd-task:` ainda usam o caminho antigo, `specs/proj_bootstrap/`. Vão para o topo do arquivo, um por task, com o caminho atual.

## 4. A decidir
- Ordem das mudanças. Sugestão: mover primeiro, trocar contratos depois.
- Se os nomes da seção 5 continuam valendo.

## 5. Nomes que o alvo previa
Estavam em `guidelines/project/architecture.md`, que deixou de listar classes. São referência, não contrato.

- `cli/models.py`: `CliMode`, `STATUS_TO_EXIT_CODE`
- `cli/utils/`: `resolve_exit_code`, `params_to_cli_flags`, `serialize_json`
- `cli/formatters/`: `SCHEMA_VERSION`, `ResultFormatterProtocol`, `FormattedNextAction`, `JsonEnvelope`, `NextActionFormatter`, `JsonResultFormatter`, `HumanResultFormatter`
- `cli/parser/`: `CliCommandBindingProtocol`, `CliHumanCommandBinding`, `CliAgentCommandBinding`
- `cli/router/`: `CliRouter`, `CliActionExecutor`, `CliIO`, `parsers/`, `emitters/`, `dispatchers/`
- `cli/runner/`: `CliRunner`, `CliModeSpec`, `CliBootstrapErrorHandler`
- `application/context.py`: `AppConfig`, `SharedContext` (`state_validator`, `action_registry`, `skill_registry`)
- `application/error_handling/`: `ErrorCode` (16 códigos), `ErrorViolation`, `ExecutionError`, `ApplicationError` e as três filhas
- `application/results/`: `ResultStatus`, `WarningItem`, `ActionActor`, `NextAction`, `ExecutionResult`
- `application/state/`: `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext`, `StateSnapshot` (via `to_snapshot()`), `StateValidatorProtocol`
- `application/commands/`: `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`
- `application/base/`: `BaseComposer`, `BaseUseCase`
- `application/registry/`: `ActionDescriptor` (com `use_case_factory`), `ActionRegistry`, `ActionInputValidator`, `SkillDescriptor`, `SkillRegistry`
