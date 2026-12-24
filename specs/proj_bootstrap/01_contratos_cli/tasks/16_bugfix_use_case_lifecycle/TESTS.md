---
approved: true
implemented: true
test_files:
  - path: "tests/app/base/use_case/test_use_case.py"
    hash: "2a22f4fa68156644c6cc230096e61bed192788479fcba0aaf1ef35fde9a3e063"
---

# Plano de Testes — Task 16: Bugfix no Ciclo de Vida de `BaseUseCase` e Propagação de Estado (`B2`, `B3`)

- **Baseline da suíte antes da task:** 124 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/base/test_use_case_lifecycle_bugfixes.py` *(consolidado na Task 20 em `tests/app/base/use_case/test_use_case.py`)*
- **Total planejado:** 6 testes unitários/contrato focados (dentro do alvo de 5–7 testes da task e do teto padrão de 15).
- **Integridade preservada:** `tests/app/base/test_use_case_and_orchestrator.py` (Task 08) permanece intocado.

---

## Casos de Teste

### 1. `test_resolve_context_application_errors_are_translated_to_execution_result`
- **Camada:** Unitário / Contrato (`B2`)
- **O que valida:** Garante que `BlockedActionError` e `CorruptedStateError` lançados por `_resolve_context()` são capturados por `BaseUseCase.run()` e traduzidos em `ExecutionResult` sem escapar exceção.
- **Entrada / Estado inicial:** Duas execuções de subclasses concretas de `BaseUseCase` (uma com `initial_state` padrão neutro e outra com `initial_state` customizado): (a) `_resolve_context()` lança `BlockedActionError` com `ErrorCode.BRANCH_MISMATCH`, `ErrorViolation`, `log_path` e `next_action` externo; (b) `_resolve_context()` lança `CorruptedStateError` com `ErrorViolation`. Ambas registram se `_execute()` ou `state_validator` foram chamados.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseUseCase` e `AbstractState`, fake de `StateValidatorPort` e fake de `LoggerPort`.
- **Resultado esperado:** Nenhuma exceção escapa; `_execute()` e `state_validator` não são chamados; `LoggerPort.exception` não é acionado; (a) retorna `status == ResultStatus.BLOCKED` com `error`, `violations`, `log_path` e `next_action` preservados, `context == WorkflowContext()` e `state == NeutralState().to_snapshot()`; (b) retorna `status == ResultStatus.CORRUPTED` com `error.code == ErrorCode.INVARIANT_VIOLATION`, `violations` preservadas, `context == WorkflowContext()` e `state == custom_initial_state.to_snapshot()`.

### 2. `test_resolve_context_unexpected_exception_returns_internal_error_with_logging`
- **Camada:** Unitário / Contrato (`B2`)
- **O que valida:** Garante que exceções inesperadas lançadas por `_resolve_context()` são registradas via `LoggerPort.exception` e convertidas em `ExecutionResult(status=ResultStatus.ERROR)` com `ErrorCode.INTERNAL_ERROR`.
- **Entrada / Estado inicial:** Subclasse concreta de `BaseUseCase` cujo `_resolve_context()` lança `RuntimeError("falha ao resolver branch")` e com `initial_state` customizado injetado.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseUseCase` e `AbstractState`, e fake de `LoggerPort`.
- **Resultado esperado:** `BaseUseCase.run()` não propaga `RuntimeError`, não executa `_execute()`, registra 1 chamada em `LoggerPort.exception` e retorna `ExecutionResult` com `status == ResultStatus.ERROR`, `data is None`, `error.code == ErrorCode.INTERNAL_ERROR`, `error.message == "falha ao resolver branch"`, `context == WorkflowContext()` e `state == custom_initial_state.to_snapshot()`.

### 3. `test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot`
- **Camada:** Unitário / Contrato (`B3`)
- **O que valida:** Garante que, quando `validate_invariants()` retorna um `AbstractState` concreto na Fase 1 e `assert_preconditions()` lança `BlockedActionError` na Fase 2, `BaseUseCase.run()` retorna `BLOCKED` carregando o `StateSnapshot` real da Fase 1 em vez de `NeutralState`.
- **Entrada / Estado inicial:** Subclasse concreta de `BaseUseCase` exigindo um estado não neutro em `required_states`, com `_resolve_context()` retornando `WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")`, usando fake de `StateValidatorPort` cuja Fase 1 retorna um `AbstractSpecState` concreto e cuja Fase 2 lança `BlockedActionError(code=ErrorCode.GATE_PRECONDITION_FAILED)`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `AbstractSpecState` e `BaseUseCase`, fake de `StateValidatorPort` e fake de `LoggerPort`.
- **Resultado esperado:** `_execute()` não é chamado; `run()` retorna `status == ResultStatus.BLOCKED`, `error.code == ErrorCode.GATE_PRECONDITION_FAILED`, `context` igual ao resolvido e `result.state == phase1_state.to_snapshot()` (com `result.state.is_neutral is False` e `result.state.name == phase1_state.name`).

### 4. `test_phase1_corrupted_error_keeps_initial_state_snapshot_and_skips_callback`
- **Camada:** Unitário / Contrato (`B3`)
- **O que valida:** Garante que, quando `validate_invariants()` lança `CorruptedStateError` na Fase 1, `on_state_evaluated` não é chamado e `result.state` permanece igual ao snapshot inicial (`NeutralState` ou `initial_state` customizado).
- **Entrada / Estado inicial:** (a) Chamada direta a `StatePreconditionValidator` com callback espião `on_state_evaluated` e `StateValidatorPort` lançando `CorruptedStateError` na Fase 1; (b) duas execuções de `BaseUseCase.run()` exigindo estado não neutro nas mesmas condições — uma sem `initial_state` e outra com `initial_state` customizado.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `AbstractState`, `AbstractSpecState` e `BaseUseCase`, fake de `StateValidatorPort`, callback gravador em memória e fake de `LoggerPort`.
- **Resultado esperado:** Em (a), `CorruptedStateError` é propagada sem invocar `on_state_evaluated` nem `assert_preconditions()`; em (b), ambas as execuções retornam `status == ResultStatus.CORRUPTED` sem executar `_execute()`, mantendo `result.state == NeutralState().to_snapshot()` na primeira e `result.state == custom_initial_state.to_snapshot()` na segunda.

### 5. `test_state_precondition_validator_preserves_backward_compatibility_without_callback`
- **Camada:** Unitário (`B3`)
- **O que valida:** Garante que `StatePreconditionValidator.__call__()` mantém retrocompatibilidade total quando `on_state_evaluated` é omitido (`None`).
- **Entrada / Estado inicial:** Duas instâncias de `StatePreconditionValidator` invocadas sem passar `on_state_evaluated`: (a) com `required_states = (NeutralState,)` e `state_validator = None`; (b) com `required_states` não neutro e fake de `StateValidatorPort` retornando um estado concreto em ambas as fases.
- **Doubles / Fixtures / Mocks:** Subclasse mínima local de `AbstractSpecState` e fake de `StateValidatorPort`.
- **Resultado esperado:** Em (a), retorna `NeutralState().to_snapshot()` sem exigir `state_validator`; em (b), executa Fase 1 seguida de Fase 2 e retorna `evaluated_state.to_snapshot()`.

### 6. `test_phase2_refined_state_overrides_phase1_snapshot_on_success`
- **Camada:** Unitário / Contrato (`B3`)
- **O que valida:** Garante que, quando a Fase 1 retorna um estado concreto e a Fase 2 retorna um estado refinado distinto em execução bem-sucedida, `on_state_evaluated` recebe o snapshot da Fase 1 e o retorno final do validador e de `BaseUseCase.run()` propaga o snapshot refinado da Fase 2.
- **Entrada / Estado inicial:** Fake de `StateValidatorPort` cuja Fase 1 retorna um `AbstractSpecState` concreto e cuja Fase 2 retorna um `AbstractTaskState` refinado (composto de spec + task), exercitado diretamente em `StatePreconditionValidator` (com callback gravador) e ponta a ponta em `BaseUseCase.run()`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `AbstractSpecState`, `AbstractTaskState` e `BaseUseCase`, fake de `StateValidatorPort`, callback gravador e fake de `LoggerPort`.
- **Resultado esperado:** Na chamada direta ao `StatePreconditionValidator`, `on_state_evaluated` recebe exatamente `[phase1_state.to_snapshot()]` e o valor retornado é `phase2_state.to_snapshot()`; em `BaseUseCase.run()`, retorna `status == ResultStatus.OK`, `data` esperado e `result.state == phase2_state.to_snapshot()`.
