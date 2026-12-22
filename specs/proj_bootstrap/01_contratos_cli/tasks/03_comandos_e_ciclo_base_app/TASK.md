---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 02_estado_abstrato_e_execution_result
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 03: Comandos Atômicos, Contexto Compartilhado e Ciclo de Vida `app/base/`

## 1. Objetivo
Implementar a hierarquia de comandos (`BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`), o contexto compartilhado base (`AppConfig`, `SharedContext`) e as abstrações centrais de `app/base/` (`BaseContainer`, `BaseUseCase` com validação de estado em duas fases, pilha LIFO fixa, `rollback()` e captura centralizada de erros, e `BaseOrchestrator` como fábrica de `BaseUseCase`).

## 2. Dependências Prévias
- `02_estado_abstrato_e_execution_result` (fornece `AbstractState`, `NeutralState`, `StateSnapshot`, `StateValidatorPort`, `ExecutionResult`, além de `exceptions.py`, `models.py` e `SkillRegistry` da Task 01).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/exceptions.py` — `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`, `IrreversibleCommandError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills.py` — `SkillRegistry` (Task 01).
- `src/py_sdd_toolkit/app/state/` — `AbstractState`, `NeutralState`, `StateValidatorPort` (Task 02).
- `src/py_sdd_toolkit/app/results/` — `ExecutionResult`, `ResultStatus`, `ErrorCode`, `WarningItem`, `WorkflowContext`, `NextAction` (Tasks 01–02).
- `docs/references/code_conventions/config_and_globals.md:1-8` — configuração tipada via `SharedContext`, sem estado global mutável.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/commands.py` — `BaseCommand(ABC, Generic[TInput, TOutput])` com `execute()` e `undo()` abstratos; `ReversibleCommand(BaseCommand[TInput, TOutput], ABC)`; `IrreversibleCommand(BaseCommand[TInput, TOutput], ABC)` com `undo()` lançando `IrreversibleCommandError`.
  - `src/py_sdd_toolkit/app/context.py` — `AppConfig(BaseModel)` (`project_root: Path`, `debug: bool = False`) e `SharedContext` imutável com `config`, `state_validator` e `skill_registry` (o campo `action_registry` será conectado na Task 04 via `allowed_wiring_files`).
  - `src/py_sdd_toolkit/app/base/__init__.py` — fachada do subpacote `app.base` (`__all__`).
  - `src/py_sdd_toolkit/app/base/container.py` — `BaseContainer(ABC, Generic[TOrchestrator])` recebendo `SharedContext` e definindo `build() -> TOrchestrator`.
  - `src/py_sdd_toolkit/app/base/use_case.py` — `BaseUseCase(ABC, Generic[TInput, TOutput])` com `action: ClassVar[str]`, `required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)`, pilha LIFO fixa `_executed_commands`, `_run_command()`, `rollback()` idempotente, validação em duas fases (`validate_invariants` -> `assert_preconditions` -> `evaluated_state.to_snapshot()`), tradução de `ApplicationError` e captura de `Exception` inesperada com log em `stderr`, além de validação de `next_action` via protocolo estrutural compatível com `ActionRegistry` e via `SkillRegistry`.
  - `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator(ABC, Generic[TInput, TOutput])` com `create_use_case()` abstrato e `execute(input_dto)` criando nova instância de `BaseUseCase` por execução.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar comandos, contexto e classes base.

## 5. Contratos e Snippets de Referência

### `app/commands.py` e `app/context.py`
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.exceptions import IrreversibleCommandError
from py_sdd_toolkit.app.registry.skills import SkillRegistry
from py_sdd_toolkit.app.state.ports import StateValidatorPort

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseCommand(ABC, Generic[TInput, TOutput]):
    @abstractmethod
    def execute(self, input_dto: TInput) -> TOutput: ...

    @abstractmethod
    def undo(self) -> None: ...


class ReversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explícita para comandos atômicos com reversão real em undo()."""


class IrreversibleCommand(BaseCommand[TInput, TOutput], ABC):
    def undo(self) -> None:
        raise IrreversibleCommandError(
            f"Comando irreversível não suporta rollback: {type(self).__name__}."
        )


class AppConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    project_root: Path
    debug: bool = False


@dataclass(frozen=True)
class SharedContext:
    config: AppConfig
    state_validator: StateValidatorPort | None = None
    skill_registry: SkillRegistry | None = None
```

### `app/base/container.py`, `app/base/orchestrator.py` e `app/base/use_case.py`
```python
from abc import ABC, abstractmethod
import logging
from typing import Any, ClassVar, Generic, Protocol, TypeVar

from py_sdd_toolkit.app.commands import BaseCommand, ReversibleCommand
from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.exceptions import ApplicationError, InternalApplicationError
from py_sdd_toolkit.app.registry.skills import SkillRegistry
from py_sdd_toolkit.app.results.enums import ErrorCode, ResultStatus
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.models import (
    ExecutionError,
    NextAction,
    WarningItem,
    WorkflowContext,
)
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models import StateSnapshot
from py_sdd_toolkit.app.state.ports import StateValidatorPort

logger = logging.getLogger(__name__)
TOrchestrator = TypeVar("TOrchestrator", bound="BaseOrchestrator[Any, Any]")


class NextActionValidatorPort(Protocol):
    def validate_next_action(self, next_action: NextAction) -> None: ...


class BaseContainer(ABC, Generic[TOrchestrator]):
    def __init__(self, context: SharedContext) -> None:
        self._context = context

    @abstractmethod
    def build(self) -> TOrchestrator: ...


class BaseOrchestrator(ABC, Generic[TInput, TOutput]):
    @abstractmethod
    def create_use_case(self) -> BaseUseCase[TInput, TOutput]: ...

    def execute(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        use_case = self.create_use_case()
        return use_case.run(input_dto)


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
            return ExecutionResult.ok(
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
            return ExecutionResult.failed(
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

## 6. Critérios Objetivos de Conclusão
1. `ReversibleCommand` executa `execute()` e `undo()`; `IrreversibleCommand.undo()` lança `IrreversibleCommandError`.
2. `BaseContainer` monta `BaseOrchestrator` a partir de `SharedContext`, e cada chamada a `BaseOrchestrator.execute()` instancia um novo `BaseUseCase` sem estado residual entre chamadas.
3. `BaseUseCase.run()` com `required_states = (NeutralState,)` executa sem exigir `state_validator` e preenche `state` com `NeutralState().to_snapshot()`; quando exige estado não neutro, falha com `ERROR`/`INTERNAL_ERROR` se `state_validator` estiver ausente e aplica Fase 1 (`CORRUPTED`) antes de Fase 2 (`BLOCKED`).
4. Falha durante `_execute()` aciona `rollback()` desfazendo apenas os `ReversibleCommand` concluídos em ordem LIFO; falhas durante `undo()` geram `WarningItem` + log em `stderr` sem sobrescrever o erro original; `rollback()` é idempotente.
5. Exceções não herdadas de `ApplicationError` escapando de `_execute()` são convertidas em `ExecutionResult` com `status = ERROR` e `error.code = INTERNAL_ERROR` (registrando log em `stderr`).
6. `next_action` presente no resultado é validado contra `action_registry` e `skill_registry` quando configurados.
7. Cobertura de 5 a 10 testes unitários em `tests/app/` com `ruff` e `mypy --strict` limpos.
