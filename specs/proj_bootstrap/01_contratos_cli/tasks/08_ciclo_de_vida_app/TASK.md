---
approved: false
implemented: false
task_type: task
spec_version: 3
depends_on:
  - 02_skill_registry
  - 04_estados_abstratos_e_validador
  - 06_protocolo_e_execution_result
  - 07_comandos_atomicos
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 08: Ciclo de Vida de Casos de Uso (`BaseUseCase` e `BaseOrchestrator`)

## 1. Objetivo
Implementar o motor de execução da camada `app/base/`: `BaseUseCase` (instância nova por execução com validação de estado em duas fases, pilha LIFO fixa de comandos reversíveis, `rollback()` idempotente, tradução de `ApplicationError`, captura de `Exception` inesperada com log em `stderr` e validação de `next_action`) e `BaseOrchestrator` como fábrica de `BaseUseCase`.

## 2. Dependências Prévias
- `02_skill_registry` (fornece `SkillRegistry`).
- `04_estados_abstratos_e_validador` (fornece `AbstractState`, `NeutralState`, `StateSnapshot`, `WorkflowContext`, `StateValidatorPort`).
- `06_protocolo_e_execution_result` (fornece `ExecutionResult`, `ExecutionResultFactory`, `WarningItem`, `NextAction`).
- `07_comandos_atomicos` (fornece `BaseCommand`, `ReversibleCommand`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/` — `ApplicationError`, `InternalApplicationError`, `ExecutionError`, `ErrorCode` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/state/` — `WorkflowContext`, `StateSnapshot`, `AbstractState`, `NeutralState`, `StateValidatorPort` (Tasks 03–04).
- `src/py_sdd_toolkit/app/results/` — `ExecutionResult`, `ExecutionResultFactory`, `WarningItem`, `NextAction` (Tasks 05–06).
- `src/py_sdd_toolkit/app/commands/base.py` — `BaseCommand`, `ReversibleCommand` (Task 07).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/base/__init__.py` — fachada inicial do subpacote `app.base` (`__all__`).
  - `src/py_sdd_toolkit/app/base/use_case.py` — `NextActionValidatorPort(Protocol)` e `BaseUseCase(ABC, Generic[TInput, TOutput])` com `action: ClassVar[str]`, `required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)`, pilha LIFO fixa `_executed_commands`, `_run_command()`, `rollback()` idempotente, `_validate_state()` em duas fases (`validate_invariants` -> `assert_preconditions` -> `evaluated.to_snapshot()`), tradução de `ApplicationError`, captura de `Exception` inesperada com log em `stderr` e `_validate_next_action()`.
  - `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator(ABC, Generic[TInput, TOutput])` com `create_use_case()` abstrato e `execute(input_dto)` criando nova instância limpa de `BaseUseCase` por execução.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `BaseUseCase`, `BaseOrchestrator` e `NextActionValidatorPort`.

## 5. Contratos e Snippets de Referência

### `app/base/use_case.py`
```python
from __future__ import annotations

from abc import ABC, abstractmethod
import logging
from typing import Any, ClassVar, Generic, Protocol, TypeVar

from py_sdd_toolkit.app.commands.base import BaseCommand, ReversibleCommand
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError, InternalApplicationError
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.app.state.ports import StateValidatorPort

logger = logging.getLogger(__name__)
TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")
TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


class NextActionValidatorPort(Protocol):
    def validate_next_action(self, next_action: NextAction) -> None: ...


class BaseUseCase(ABC, Generic[TInput, TOutput]):
    action: ClassVar[str]
    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None = None,
        action_registry: NextActionValidatorPort | None = None,
        skill_registry: SkillRegistry | None = None,
    ) -> None:
        self._state_validator = state_validator
        self._action_registry = action_registry
        self._skill_registry = skill_registry
        self._executed_commands: list[ReversibleCommand[Any, Any]] = []
        self._warnings: list[WarningItem] = []

    def _run_command(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        output = command.execute(cmd_input)
        if isinstance(command, ReversibleCommand):
            self._executed_commands.append(command)
        return output

    def rollback(self) -> None:
        while self._executed_commands:
            command = self._executed_commands.pop()
            try:
                command.undo()
            except Exception as exc:
                logger.exception("Falha no rollback de %s", type(command).__name__)
                self._warnings.append(
                    WarningItem(
                        code="ROLLBACK_FAILED",
                        message=str(exc),
                        target=type(command).__name__,
                    )
                )

    def _resolve_context(self, input_dto: TInput) -> WorkflowContext:
        return WorkflowContext()

    def _build_next_action(self, output: TOutput) -> NextAction | None:
        return None

    @abstractmethod
    def _execute(self, input_dto: TInput) -> TOutput: ...

    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        context = self._resolve_context(input_dto)
        state_snapshot: StateSnapshot = NeutralState().to_snapshot()
        try:
            state_snapshot = self._validate_state(context)
            output = self._execute(input_dto)
            next_action = self._build_next_action(output)
            self._validate_next_action(next_action)
            return ExecutionResultFactory.ok(
                action=self.action,
                data=output,
                warnings=tuple(self._warnings),
                next_action=next_action,
                context=context,
                state=state_snapshot,
            )
        except ApplicationError as exc:
            self.rollback()
            self._validate_next_action(exc.next_action)
            return ExecutionResult(
                status=exc.status,
                action=self.action,
                error=ExecutionError(
                    code=exc.code,
                    message=exc.message,
                    violations=exc.violations,
                    log_path=exc.log_path,
                ),
                warnings=tuple(self._warnings),
                next_action=exc.next_action,
                context=context,
                state=state_snapshot,
            )
        except Exception as exc:
            self.rollback()
            logger.exception("Erro interno inesperado em '%s'", self.action)
            return ExecutionResultFactory.failed(
                action=self.action,
                error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
                warnings=tuple(self._warnings),
                context=context,
                state=state_snapshot,
            )

    def _validate_state(self, context: WorkflowContext) -> StateSnapshot:
        if self.required_states == (NeutralState,):
            return NeutralState().to_snapshot()
        if self._state_validator is None:
            raise InternalApplicationError(
                f"StateValidatorPort ausente para ação com pré-condições: '{self.action}'."
            )
        self._state_validator.validate_invariants(context)
        evaluated = self._state_validator.assert_preconditions(context, self.required_states)
        return evaluated.to_snapshot()

    def _validate_next_action(self, next_action: NextAction | None) -> None:
        if next_action is None:
            return
        if self._action_registry is not None:
            self._action_registry.validate_next_action(next_action)
        if next_action.skill is not None and self._skill_registry is not None:
            self._skill_registry.validate_skill(next_action.skill)
```

### `app/base/orchestrator.py`
```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.app.base.use_case import BaseUseCase
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseOrchestrator(ABC, Generic[TInput, TOutput]):
    @abstractmethod
    def create_use_case(self) -> BaseUseCase[TInput, TOutput]: ...

    def execute(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        use_case = self.create_use_case()
        return use_case.run(input_dto)
```

## 6. Critérios Objetivos de Conclusão
1. Cada chamada a `BaseOrchestrator.execute()` instancia um novo `BaseUseCase` sem estado residual entre chamadas.
2. `BaseUseCase.run()` com `required_states = (NeutralState,)` executa sem exigir `state_validator` e preenche `state` com `NeutralState().to_snapshot()`; com estados não neutros, falha com `ERROR`/`INTERNAL_ERROR` se `state_validator` estiver ausente e aplica Fase 1 (`CORRUPTED`) antes de Fase 2 (`BLOCKED`).
3. Falha durante `_execute()` aciona `rollback()` desfazendo apenas os `ReversibleCommand` concluídos em ordem LIFO; falhas durante `undo()` geram `WarningItem` + log sem sobrescrever o erro original; `rollback()` é idempotente.
4. Exceções não herdadas de `ApplicationError` escapando de `_execute()` são convertidas em `ExecutionResult` com `status = ERROR` e `error.code = INTERNAL_ERROR`.
5. `next_action` presente no resultado é validado contra `action_registry` e `skill_registry` quando configurados.
6. Cobertura de 6 a 10 testes unitários em `tests/app/base/` com `ruff` e `mypy --strict` limpos.
