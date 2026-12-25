---
approved: true
implemented: true
task_type: bugfix
requires_tests: true
spec_version: 9
depends_on:
  - 00_01_15_skills_use_case_e_comandos
allowed_wiring_files: []
allowed_existing_files:
  - src/py_sdd_toolkit/app/base/use_case/base.py
  - src/py_sdd_toolkit/app/base/use_case/state_validator.py
fast_track: false
---

# Task 16: Bugfix no Ciclo de Vida de `BaseUseCase` e Propagação de Estado (`B2`, `B3`)

## 1. Objetivo
Corrigir os dois defeitos de ciclo de vida e contrato identificados na revisão ([REVIEW.md](../../REVIEW.md)) no subpacote `app/base/use_case/`:
- **`B2` (`_resolve_context` fora do `try/except` em `BaseUseCase.run()`):**
  - *Comportamento atual:* `self._resolve_context(input_dto)` é invocado antes do bloco `try/except` em `BaseUseCase.run()`, fazendo com que tanto subclasses de `ApplicationError` (ex.: `BlockedActionError`, `CorruptedStateError`) quanto exceções inesperadas lançadas durante a resolução de contexto escapem sem conversão para `ExecutionResult`.
  - *Comportamento esperado:* `context` inicia com fallback seguro `WorkflowContext()` antes do `try:`, e `self._resolve_context(input_dto)` executa dentro do bloco `try/except`, garantindo que qualquer falha na resolução de contexto seja traduzida deterministicamente por `_handle_error()` em `ExecutionResult` (`BLOCKED`, `CORRUPTED` ou `ERROR` + log em `stderr`).
- **`B3` (descarte do `AbstractState` avaliado na Fase 1 ao bloquear na Fase 2):**
  - *Comportamento atual:* `StatePreconditionValidator.__call__()` descarta o `AbstractState` retornado por `validate_invariants(context)`. Quando `assert_preconditions(...)` lança `BlockedActionError` na Fase 2, `BaseUseCase._handle_error()` retorna `ExecutionResult` com `NeutralState` em vez do estado real avaliado.
  - *Comportamento esperado:* o estado retornado na Fase 1 (`validate_invariants`) é imediatamente propagado como `StateSnapshot` para `BaseUseCase` antes da Fase 2 (`assert_preconditions`), garantindo que bloqueios na Fase 2 retornem `ExecutionResult(status=BLOCKED)` carregando o `StateSnapshot` real do estado avaliado.

## 2. Dependências Prévias
- `00_01_15_skills_use_case_e_comandos` (todas as tasks originais da spec implementadas antes do ciclo pós-review).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `src/py_sdd_toolkit/app/base/use_case/base.py:169-214` — `BaseUseCase.run()`, `_execute_action()` e `_handle_error()`.
- `src/py_sdd_toolkit/app/base/use_case/state_validator.py:34-43` — `StatePreconditionValidator.__call__()` (execução das Fases 1 e 2 via `StateValidatorPort`).
- `src/py_sdd_toolkit/app/state/ports.py` — contrato `StateValidatorPort.validate_invariants() -> AbstractState` e `assert_preconditions() -> AbstractState`.
- `tests/app/base/test_use_case_and_orchestrator.py:296-352` — suíte existente da Task 08 (hash travado; NÃO alterar).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/app/base/use_case/
├── base.py                             # [A] Envolve _resolve_context() no try/except
│                                       #     com fallback WorkflowContext() e atualiza
│                                       #     _state_snapshot via callback da Fase 1
└── state_validator.py                  # [A] Propaga invariant_state.to_snapshot() via
                                        #     on_state_evaluated antes da Fase 2

tests/app/base/
└── test_use_case_lifecycle_bugfixes.py # [C] Novos testes TDD dedicados a B2 e B3
                                        #     (preserva intacto o arquivo da Task 08)
```

Os arquivos em `allowed_existing_files` (`base.py` e `state_validator.py`) pertencem ao escopo direto de `B2` e `B3` aprovados em `REVIEW.md`. O arquivo de teste da Task 08 (`tests/app/base/test_use_case_and_orchestrator.py`) permanece intocado para preservar sua trava SHA-256.

## 5. Contratos e Snippets de Referência

### `src/py_sdd_toolkit/app/base/use_case/state_validator.py`
```python
from collections.abc import Callable


class StatePreconditionValidator:
    def __call__(
        self,
        context: WorkflowContext,
        *,
        action: str,
        on_state_evaluated: Callable[[StateSnapshot], None] | None = None,
    ) -> StateSnapshot:
        if self._required_states == (NeutralState,):
            return self._initial_state.to_snapshot()
        if self._state_validator is None:
            raise InternalApplicationError(
                f"StateValidatorPort ausente para ação com pré-condições: '{action}'."
            )
        invariant_state = self._state_validator.validate_invariants(context)
        if on_state_evaluated is not None:
            on_state_evaluated(invariant_state.to_snapshot())
        evaluated = self._state_validator.assert_preconditions(context, self._required_states)
        return evaluated.to_snapshot()
```

### `src/py_sdd_toolkit/app/base/use_case/base.py`
```python
class BaseUseCase(ABC, Generic[TInput, TOutput]):
    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        context = WorkflowContext()
        self._state_snapshot = self._initial_state.to_snapshot()
        try:
            context = self._resolve_context(input_dto)
            return self._execute_action(input_dto, context)
        except Exception as exc:
            return self._handle_error(exc, context)

    def _execute_action(
        self,
        input_dto: TInput,
        context: WorkflowContext,
    ) -> ExecutionResult[TOutput]:
        self._state_snapshot = self._state_precondition_validator(
            context,
            action=self.action,
            on_state_evaluated=self._update_state_snapshot,
        )
        output = self._execute(input_dto)
        next_action = self._build_and_validate_next_action(output)
        return ExecutionResultFactory.ok(
            action=self.action,
            data=output,
            warnings=tuple(self._warnings),
            next_action=next_action,
            context=context,
            state=self._state_snapshot,
        )

    def _update_state_snapshot(self, snapshot: StateSnapshot) -> None:
        self._state_snapshot = snapshot
```

## 6. Critérios Objetivos de Conclusão
1. (`B2`) Quando `_resolve_context(input_dto)` lança `BlockedActionError` ou `CorruptedStateError`, `BaseUseCase.run()` não propaga a exceção e retorna `ExecutionResult` com o respectivo `status` (`BLOCKED`/`CORRUPTED`), `error` preservado, `context == WorkflowContext()` e `state == initial_state.to_snapshot()`.
2. (`B2`) Quando `_resolve_context(input_dto)` lança uma exceção inesperada (ex.: `RuntimeError`), `BaseUseCase.run()` registra via `LoggerPort.exception` e retorna `ExecutionResult(status=ResultStatus.ERROR)` com `ErrorCode.INTERNAL_ERROR`, sem vazar exceção.
3. (`B3`) Quando `validate_invariants(context)` retorna um `AbstractState` concreto (não neutro) e `assert_preconditions(...)` lança `BlockedActionError`, `BaseUseCase.run()` retorna `ExecutionResult(status=ResultStatus.BLOCKED)` com `result.state == evaluated_state.to_snapshot()` (e não `NeutralState`).
4. (`B3`) Quando `validate_invariants(context)` lança `CorruptedStateError` na Fase 1, `on_state_evaluated` não é chamado e `result.state` permanece o snapshot inicial (`NeutralState` ou `initial_state`).
5. (`B3`) `StatePreconditionValidator.__call__()` mantém retrocompatibilidade total quando `on_state_evaluated` é omitido (`None`) e propaga o snapshot atualizado caso a Fase 2 retorne um estado refinado em execução bem-sucedida.
6. Suíte completa (`SDD_TEST_CMD`) 100% verde (5 a 7 novos testes focados em `tests/app/base/test_use_case_lifecycle_bugfixes.py`), `SDD_CHECK_CMD` limpo e todos os `test_hash` anteriores preservados.
