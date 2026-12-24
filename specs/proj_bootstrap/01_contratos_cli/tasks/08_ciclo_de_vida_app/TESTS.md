---
approved: true
implemented: true
test_files:
  - path: "tests/app/base/test_orchestrator.py"
    hash: "4ebe9b5fec6e7e9d9e1e39ab23d32c743de6734298222226eb565e4523285c90"
  - path: "tests/app/base/use_case/test_use_case.py"
    hash: "2a22f4fa68156644c6cc230096e61bed192788479fcba0aaf1ef35fde9a3e063"
---

# Plano de Testes — Task 08: Ciclo de Vida de Casos de Uso (`BaseUseCase` e `BaseOrchestrator`)

- **Baseline da suíte antes da task:** 41 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/base/test_use_case_and_orchestrator.py` *(reorganizado na Task 20: dividido em `tests/app/base/test_orchestrator.py` e `tests/app/base/use_case/test_use_case.py`, este último consolidando também os testes `B2`/`B3` da Task 16)*
- **Total planejado:** 17 testes unitários/contrato focados (exceção ao teto padrão de 10 testes autorizada explicitamente pelo usuário pela densidade dos colaboradores em `app/base/use_case/` e `BaseOrchestrator`, mantendo cada teste atômico e com único motivo de falha).

---

## Casos de Teste

### 1. `test_base_use_case_and_orchestrator_enforce_abstract_contract`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `BaseUseCase` exige a implementação de `action` e `_execute()`, e que `BaseOrchestrator` exige a implementação de `create_use_case()`.
- **Entrada / Estado inicial:** Tentativas de instanciar diretamente `BaseUseCase` e `BaseOrchestrator`, além de subclasses parciais omitindo `action`, `_execute` ou `create_use_case`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais incompletas de `BaseUseCase` e `BaseOrchestrator`.
- **Resultado esperado:** Todas as instanciações incompletas lançam `TypeError`.

### 2. `test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state`
- **Camada:** Unitário
- **O que valida:** Garante que cada chamada a `BaseOrchestrator.execute()` cria uma nova instância limpa de `BaseUseCase` sem vazamento de pilha de comandos ou warnings entre execuções.
- **Entrada / Estado inicial:** Um orquestrador concreto acionado duas vezes consecutivas: a 1ª execução roda um `IrreversibleCommand` e falha gerando rollback e aviso; a 2ª execução conclui normalmente com sucesso.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseUseCase`, `BaseOrchestrator` e `IrreversibleCommand`, além de fake de `LoggerPort`.
- **Resultado esperado:** As duas execuções produzem instâncias distintas de `BaseUseCase`; a 1ª retorna erro com aviso de rollback, e a 2ª retorna `status == ResultStatus.OK`, `warnings == ()` e o `data` esperado sem estado residual.

### 3. `test_use_case_call_delegates_to_run`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que invocar diretamente `use_case(input_dto)` (`__call__`) delega para `use_case.run(input_dto)` retornando o mesmo contrato de `ExecutionResult`.
- **Entrada / Estado inicial:** Uma instância concreta simples de `BaseUseCase` chamada via `use_case(input_dto)` e outra instância equivalente chamada via `use_case.run(input_dto)` com o mesmo input.
- **Doubles / Fixtures / Mocks:** Subclasse mínima local de `BaseUseCase` e fake de `LoggerPort`.
- **Resultado esperado:** Ambos retornam `ExecutionResult` equivalentes com `status == ResultStatus.OK`, `action` e `data` idênticos.

### 4. `test_use_case_neutral_state_executes_without_validator_and_resolves_context`
- **Camada:** Unitário
- **O que valida:** Garante que `BaseUseCase` com `required_states = (NeutralState,)` executa sem `state_validator`, resolve `WorkflowContext` via `_resolve_context()`, mantém `next_action is None` por padrão e gera `state` a partir de `NeutralState()` ou do `initial_state` injetado.
- **Entrada / Estado inicial:** Duas execuções de um caso de uso concreto neutro com `_resolve_context()` preenchido (branch e épico): uma sem `initial_state` e outra com um `initial_state` customizado injetado no construtor, ambas com `state_validator=None`.
- **Doubles / Fixtures / Mocks:** Subclasse concreta local de `BaseUseCase`, subclasse mínima de `AbstractState` para o `initial_state` customizado e fake de `LoggerPort`.
- **Resultado esperado:** Ambas retornam `status == ResultStatus.OK`, `error is None`, `next_action is None`, `data` tipado e `context` igual ao `WorkflowContext` resolvido; a 1ª preenche `result.state` com `NeutralState().to_snapshot()` e a 2ª com `initial_state.to_snapshot()`.

### 5. `test_use_case_non_neutral_state_fails_when_state_validator_is_missing`
- **Camada:** Unitário
- **O que valida:** Garante que `StatePreconditionValidator` e `BaseUseCase` com `required_states` não neutros retornam `ERROR`/`INTERNAL_ERROR` quando `state_validator` é `None`, sem executar `_execute()`.
- **Entrada / Estado inicial:** Instância de um caso de uso concreto declarando um estado não neutro em `required_states` com `state_validator=None`.
- **Doubles / Fixtures / Mocks:** Subclasse mínima de `AbstractSpecState`, subclasse concreta de `BaseUseCase` com flag indicando se `_execute()` foi chamado e fake de `LoggerPort`.
- **Resultado esperado:** `run()` retorna `status == ResultStatus.ERROR`, `error.code == ErrorCode.INTERNAL_ERROR`, mensagem identificando a ação e ausência de `StateValidatorPort`, e `_execute()` não é executado.

### 6. `test_use_case_two_phase_state_validation_enforces_corrupted_before_blocked_and_uses_evaluated_snapshot`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que a validação de pré-condições executa estritamente Fase 1 (`validate_invariants` → `CORRUPTED`) antes de Fase 2 (`assert_preconditions` → `BLOCKED`) e grava `evaluated.to_snapshot()` quando ambas passam.
- **Entrada / Estado inicial:** Três execuções de um caso de uso concreto exigindo estado não neutro com fakes de `StateValidatorPort`: (a) Fase 1 lança `CorruptedStateError`; (b) Fase 1 passa e Fase 2 lança `BlockedActionError`; (c) ambas as fases passam retornando a instância do estado avaliado.
- **Doubles / Fixtures / Mocks:** Subclasse mínima de `AbstractSpecState`, fake de `StateValidatorPort` registrando a ordem das chamadas e fake de `LoggerPort`.
- **Resultado esperado:** Em (a), chama apenas `validate_invariants` (nunca `assert_preconditions` nem `_execute()`) e retorna `status == ResultStatus.CORRUPTED`; em (b), chama Fase 1 e depois Fase 2 (nunca `_execute()`) e retorna `status == ResultStatus.BLOCKED`; em (c), chama Fase 1, Fase 2 e `_execute()`, preenchendo `result.state` com `evaluated.to_snapshot()`.

### 7. `test_command_executor_and_use_case_rollback_reversible_commands_in_lifo_order_idempotently`
- **Camada:** Unitário
- **O que valida:** Garante que `CommandExecutor` retorna o output tipado de cada comando, empilha apenas comandos concluídos com sucesso, reverte comandos reversíveis em ordem estrita LIFO em caso de falha e mantém `rollback()` idempotente.
- **Entrada / Estado inicial:** Caso de uso concreto executando `cmd1`, `cmd2` e `cmd3` (`ReversibleCommand`), onde `cmd3` lança `BlockedActionError` durante `execute()`; após `run()`, invoca-se `use_case.rollback()` novamente.
- **Doubles / Fixtures / Mocks:** Subclasses locais em memória de `ReversibleCommand` registrando `execute()` e `undo()` em lista compartilhada e fake de `LoggerPort`.
- **Resultado esperado:** `cmd1` e `cmd2` retornam outputs esperados; `cmd3.undo()` nunca é invocado; a reversão ocorre na ordem estrita `cmd2` → `cmd1`; `result.warnings == ()`; o erro original de `cmd3` é preservado; a chamada explícita adicional a `use_case.rollback()` não executa nenhum `undo()` novo.

### 8. `test_rollback_records_warning_for_irreversible_command_and_continues_unwinding`
- **Camada:** Unitário
- **O que valida:** Garante que o rollback LIFO captura explicitamente `IrreversibleCommandError`, registra `LoggerPort.warning` e `WarningItem(code="ROLLBACK_IRREVERSIBLE")`, e continua revertendo comandos anteriores sem mascarar o erro original.
- **Entrada / Estado inicial:** Caso de uso concreto executando `cmd1` (`ReversibleCommand`) e `cmd2` (`IrreversibleCommand`) via `_run_command()`, lançando em seguida `BlockedActionError` com `ErrorCode.GATE_PRECONDITION_FAILED`.
- **Doubles / Fixtures / Mocks:** Subclasses locais de `ReversibleCommand` e `IrreversibleCommand` e fake de `LoggerPort` capturando `warning()` e `exception()`.
- **Resultado esperado:** `cmd1.undo()` é executado mesmo após `cmd2.undo()` lançar `IrreversibleCommandError`; `result.status == ResultStatus.BLOCKED` e `result.error.code == ErrorCode.GATE_PRECONDITION_FAILED`; `result.warnings` contém exatamente `WarningItem(code="ROLLBACK_IRREVERSIBLE", target=...)`; `LoggerPort.warning` recebe 1 chamada e `LoggerPort.exception` não é chamado.

### 9. `test_rollback_records_warning_for_undo_exception_and_continues_unwinding`
- **Camada:** Unitário
- **O que valida:** Garante que uma exceção inesperada durante `undo()` de um comando gera `WarningItem(code="ROLLBACK_FAILED")` e log via `LoggerPort.exception`, sem interromper o rollback dos comandos restantes nem sobrescrever o erro original.
- **Entrada / Estado inicial:** Caso de uso concreto executando `cmd1` (`ReversibleCommand`) e `cmd2` (`ReversibleCommand` cujo `undo()` lança `RuntimeError("erro no undo")`) via `_run_command()`, lançando em seguida `BlockedActionError` com `ErrorCode.TESTS_FAILED`.
- **Doubles / Fixtures / Mocks:** Subclasses locais de `ReversibleCommand` e fake de `LoggerPort` capturando `exception()`.
- **Resultado esperado:** `cmd1.undo()` é executado após a falha em `cmd2.undo()`; `result.status == ResultStatus.BLOCKED` e `result.error.code == ErrorCode.TESTS_FAILED`; `result.warnings` contém exatamente `WarningItem(code="ROLLBACK_FAILED", message="erro no undo", target=...)`; `LoggerPort.exception` recebe exatamente 1 chamada para `cmd2`.

### 10. `test_use_case_translates_application_errors_preserving_status_metadata_and_warnings`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `UseCaseErrorHandler` traduz `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` preservando `status`, `code`, `message`, `violations`, `log_path`, `next_action`, `context`, `state` e `warnings` acumulados, sem acionar `LoggerPort.exception`.
- **Entrada / Estado inicial:** Três execuções de casos de uso concretos: (a) executa `IrreversibleCommand` e lança `BlockedActionError` com `ErrorViolation`, `log_path`, `next_action` e `WorkflowContext` customizado; (b) lança `CorruptedStateError` com `ErrorViolation`; (c) lança `InternalApplicationError` com `log_path`.
- **Doubles / Fixtures / Mocks:** Subclasses locais de `BaseUseCase`, `IrreversibleCommand` e fake de `LoggerPort`.
- **Resultado esperado:** Cada erro é convertido para o respectivo `ResultStatus` (`BLOCKED`, `CORRUPTED`, `ERROR`) com `data is None`, mantendo integralmente `error`, `violations`, `log_path`, `next_action`, `context`, `state` e `warnings`, sem nenhuma chamada a `LoggerPort.exception`.

### 11. `test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que exceções não herdadas de `ApplicationError` que escapam de `_execute()` acionam `rollback()`, registram log via `LoggerPort.exception` e retornam `ExecutionResult` com `status == ERROR` e `error.code == INTERNAL_ERROR`.
- **Entrada / Estado inicial:** Caso de uso concreto com `WorkflowContext` preenchido executando um `ReversibleCommand` e um `IrreversibleCommand` via `_run_command()`, seguido de `RuntimeError("falha inesperada")`.
- **Doubles / Fixtures / Mocks:** Subclasses locais de `BaseUseCase`, `ReversibleCommand`, `IrreversibleCommand` e fake de `LoggerPort`.
- **Resultado esperado:** O comando reversível sofre `undo()`, o irreversível adiciona `WarningItem(code="ROLLBACK_IRREVERSIBLE")`, o resultado retorna `status == ResultStatus.ERROR`, `data is None`, `error.code == ErrorCode.INTERNAL_ERROR`, `error.message == "falha inesperada"`, `context` e `warnings` preservados, e `LoggerPort.exception` registra 1 chamada.

### 12. `test_use_case_logger_factory_configures_stderr_null_propagate_and_avoids_duplicate_handlers`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `UseCaseLoggerFactory.create()` configura corretamente `STDERR` (padrão), `NULL` e `PROPAGATE`, limpa handlers prévios sem duplicação, retorna `logging.Logger` compatível com `LoggerPort` e é aplicado por `BaseUseCase` quando `logger=None`.
- **Entrada / Estado inicial:** Chamadas sequenciais a `UseCaseLoggerFactory.create()` com nome isolado para `LoggerType.STDERR` (duas vezes consecutivas), `LoggerType.NULL` e `LoggerType.PROPAGATE`, além da instanciação de `BaseUseCase` sem `logger` explícito com `logger_type=LoggerType.STDERR` e `logger_type=LoggerType.NULL`.
- **Doubles / Fixtures / Mocks:** Nenhum (usa `logging.getLogger` real com nomes isolados e limpeza de handlers ao final).
- **Resultado esperado:** `STDERR` tem 1 `StreamHandler` em `sys.stderr` com formatter e `propagate is True` mesmo após 2ª chamada; `NULL` tem 1 `NullHandler` e `propagate is False`; `PROPAGATE` não tem handlers próprios e `propagate is True`; os loggers retornados satisfazem `LoggerPort`; `BaseUseCase` aplica o `logger_type` solicitado quando `logger=None`.

### 13. `test_use_case_logger_factory_rejects_unsupported_logger_type`
- **Camada:** Unitário
- **O que valida:** Garante que `UseCaseLoggerFactory.create()` rejeita um `logger_type` não suportado lançando `InternalApplicationError`.
- **Entrada / Estado inicial:** Chamada a `UseCaseLoggerFactory.create("test.invalid", logger_type=...)` passando um valor fora do enum `LoggerType`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Lança `InternalApplicationError` com `code == ErrorCode.INTERNAL_ERROR` e mensagem informando o tipo não suportado.

### 14. `test_next_action_validator_accepts_none_unconfigured_registries_and_valid_next_action`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `NextActionValidator` aceita `None`, aceita `NextAction` quando registries não estão configurados ou quando `skill is None`, e valida `NextAction` completo contra `NextActionValidatorPort` e `SkillRegistry` real preservando `next_action` no sucesso.
- **Entrada / Estado inicial:** `NextActionValidator` acionado diretamente com `None`, sem registries, e com `NextAction` sem `skill`; em seguida, `BaseUseCase` de sucesso com `SkillRegistry` real (contendo 1 skill registrada) e fake de `NextActionValidatorPort` retornando `NextAction` válido com ação e skill registradas.
- **Doubles / Fixtures / Mocks:** `SkillRegistry` real (Task 02), fake de `NextActionValidatorPort`, subclasse local de `BaseUseCase` e fake de `LoggerPort`.
- **Resultado esperado:** As chamadas diretas retornam `None` ou o próprio `NextAction` sem erro; na execução do `BaseUseCase`, ambos os validadores são acionados e `result` retorna `status == ResultStatus.OK` com `result.next_action` preservado.

### 15. `test_next_action_validation_failure_on_success_triggers_rollback_and_returns_blocked`
- **Camada:** Unitário
- **O que valida:** Garante que uma falha na validação de `NextAction` (ação não registrada ou skill ausente no `SkillRegistry` real) após `_execute()` aciona rollback dos comandos executados e converte o resultado em `BLOCKED` (`INVALID_ARGUMENT`).
- **Entrada / Estado inicial:** Duas execuções de `BaseUseCase` que rodam um `ReversibleCommand` com sucesso e devolvem `NextAction` inválido: (a) `skill` não registrada no `SkillRegistry` real; (b) `action` rejeitada pelo fake de `NextActionValidatorPort` com `BlockedActionError(INVALID_ARGUMENT)`.
- **Doubles / Fixtures / Mocks:** `SkillRegistry` real (Task 02), fake de `NextActionValidatorPort`, subclasse local de `ReversibleCommand` e fake de `LoggerPort`.
- **Resultado esperado:** Em ambos os casos, o `ReversibleCommand` executado previamente sofre `undo()` e `run()` retorna `status == ResultStatus.BLOCKED` com `error.code == ErrorCode.INVALID_ARGUMENT`.

### 16. `test_next_action_validation_runs_on_application_error_next_action`
- **Camada:** Unitário
- **O que valida:** Garante que `UseCaseErrorHandler` também valida `exc.next_action` via `NextActionValidator` quando `_execute()` lança `ApplicationError`.
- **Entrada / Estado inicial:** Duas execuções de `BaseUseCase` com `SkillRegistry` real e fake de `NextActionValidatorPort`: (a) `_execute()` lança `BlockedActionError` com `next_action` contendo ação e skill registradas; (b) `_execute()` lança `BlockedActionError` com `next_action` contendo skill não registrada no `SkillRegistry`.
- **Doubles / Fixtures / Mocks:** `SkillRegistry` real (Task 02), fake de `NextActionValidatorPort` e fake de `LoggerPort`.
- **Resultado esperado:** Em (a), retorna `ExecutionResult` com `status == ResultStatus.BLOCKED` preservando `next_action` validado; em (b), `SkillNotFoundError` é propagada pelo validador.

### 17. `test_base_and_use_case_public_facades_export_all_contracts_and_preserve_app_exports`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas `app.base.use_case`, `app.base` e `app` reexportam todos os contratos públicos da task em `__all__` por referência idêntica sem quebrar os exports preexistentes de `app`.
- **Entrada / Estado inicial:** Importação dos pacotes `py_sdd_toolkit.app.base.use_case`, `py_sdd_toolkit.app.base` e `py_sdd_toolkit.app`, bem como dos módulos canônicos internos de `app/base/`, inspecionando `__all__` e identidades de objeto.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `app.base.use_case.__all__` contém os 10 contratos públicos (`BaseUseCase`, `CommandExecutor`, `LoggerPort`, `LoggerType`, `NextActionValidator`, `NextActionValidatorPort`, `SkillValidatorPort`, `StatePreconditionValidator`, `UseCaseErrorHandler`, `UseCaseLoggerFactory`) idênticos às suas definições canônicas; `app.base.__all__` expõe `BaseUseCase`, `BaseOrchestrator` e os contratos públicos de `use_case`; `app.__all__` inclui `BaseUseCase`, `BaseOrchestrator`, `LoggerPort`, `NextActionValidatorPort` e `SkillValidatorPort` por referência idêntica e preserva todos os exports das tasks 01 a 07.
