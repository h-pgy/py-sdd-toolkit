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
O código ainda usa a arquitetura anterior ao padrão atual, e `guidelines/project/architecture.md` foi reduzido ao mínimo na `00_03`. O objetivo é, nesta ordem:

1. completar `guidelines/project/architecture.md`, a partir do padrão e das skills atuais, como em um projeto novo;
2. levar `src/` e `tests/` até ele, sem mudar o que a CLI faz, fora o que a seção 4 decidir.

Precisa terminar antes do `init`, que distribui esse padrão a outros projetos.

## 3. O que já se sabe
- `app/` vira `application/`. Hoje `src/` só tem `app/` e `cli/`; `domain/`, `integrations/` e `utils/` nascem quando houver conteúdo.
- `BaseContainer` e `BaseOrchestrator` saem. `BaseComposer` monta as dependências e devolve o `BaseUseCase` pronto.
- O padrão proíbe `Factory` e `Protocol` de implementação única. As factories viram funções e `ResultProtocol` sai. Os nomes novos são sugestão:

  | Hoje | Sugestão | Arquivos em `src/` e `tests/` |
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
- O que da seção 5 continua valendo.
- Quem converte `ApplicationError` em `ExecutionResult`. Hoje são dois: `app/base/use_case/error_handler.py:43` e, na borda, `cli/router/emitters/error_mapper.py:13`. Sugestão: manter no `BaseUseCase` as que passam por ele, porque só ele tem `context`, `state` e os avisos de rollback.
- O que o envelope traz na exceção inesperada. Pelo padrão, o caso de uso desfaz os comandos e relança, e a `cli/` captura em um ponto só. Hoje `app/base/use_case/base.py:177` captura tudo, e a borda (`cli/runner/error_handler.py:62`) responde com `action="bootstrap"`, sem `context`, `state` nem avisos de rollback. Sugestão: responder com o comando chamado e deixar `bootstrap` só para falha anterior a ele. Os testes que esperam `INTERNAL_ERROR` vindo do caso de uso mudam.
- Se vale ter uma skill para criar comandos sobre a arquitetura nova. A antiga, `toolkit-create-command`, saiu na `00_03`.

## 5. O que o alvo antigo previa
É referência, não contrato. O texto completo, com os invariantes de cada parte, está no Git: `git show d7efe6f:guidelines/project/architecture.md`.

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
