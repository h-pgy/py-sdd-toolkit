---
approved: true
implemented: true
task_type: task
spec_version: 4
depends_on:
  - 00_01_02_skill_registry
  - 00_01_04_estados_abstratos_e_validador
  - 00_01_06_protocolo_e_execution_result
  - 00_01_07_comandos_atomicos
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 08: Ciclo de Vida de Casos de Uso (`BaseUseCase` e `BaseOrchestrator`)

## 1. Objetivo
Implementar o motor de execução da camada `app/base/`: promover `use_case` a um subpacote coeso (`app/base/use_case/`) organizado por composição de colaboradores de responsabilidade única (`LoggerType`/`UseCaseLoggerFactory`, `LoggerPort`/`NextActionValidatorPort`/`SkillValidatorPort`, `StatePreconditionValidator`, `NextActionValidator`, `CommandExecutor`, `UseCaseErrorHandler` e `BaseUseCase` com `run()` atuando apenas como *dispatch* enxuto entre sucesso e tratamento de erro), além de `BaseOrchestrator` como fábrica de `BaseUseCase` em `app/base/orchestrator.py`.

## 2. Dependências Prévias
- `00_01_02_skill_registry` (fornece `SkillDescriptor` e `SkillRegistry` compatível com `SkillValidatorPort`).
- `00_01_04_estados_abstratos_e_validador` (fornece `AbstractState`, `NeutralState`, `StateSnapshot`, `WorkflowContext`, `StateValidatorPort`).
- `00_01_06_protocolo_e_execution_result` (fornece `ExecutionResult`, `ExecutionResultFactory`, `WarningItem`, `NextAction`).
- `00_01_07_comandos_atomicos` (fornece `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` e `IrreversibleCommandError`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/` — `ApplicationError`, `InternalApplicationError`, `ExecutionError`, `ErrorCode` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/` — `SkillDescriptor` e `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/state/` — `WorkflowContext`, `StateSnapshot`, `AbstractState`, `NeutralState`, `StateValidatorPort` (Tasks 03–04).
- `src/py_sdd_toolkit/app/results/` — `ExecutionResult`, `ExecutionResultFactory`, `WarningItem`, `NextAction` (Tasks 05–06).
- `src/py_sdd_toolkit/app/commands/` — `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` e `IrreversibleCommandError` (Task 07).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/base/__init__.py` — fachada inicial do subpacote `app.base` (`__all__`).
  - `src/py_sdd_toolkit/app/base/use_case/__init__.py` — fachada do subpacote `app.base.use_case` (`__all__`), preservando `from py_sdd_toolkit.app.base.use_case import BaseUseCase, LoggerPort, NextActionValidatorPort, SkillValidatorPort`.
  - `src/py_sdd_toolkit/app/base/use_case/logger.py` — `LoggerType(StrEnum)` (`STDERR`, `NULL`, `PROPAGATE`) e `UseCaseLoggerFactory`, fábrica dedicada que cria/configura `logging.Logger` (compatível com `LoggerPort`) por nome e tipo (padrão `LoggerType.STDERR`), sem logger global em nível de módulo.
  - `src/py_sdd_toolkit/app/base/use_case/ports.py` — `LoggerPort(Protocol)` (`warning`, `exception`), `NextActionValidatorPort(Protocol)` (`validate_next_action`) e `SkillValidatorPort(Protocol)` (`validate_skill`).
  - `src/py_sdd_toolkit/app/base/use_case/state_validator.py` — `StatePreconditionValidator`, colaborador *callable* responsável pela validação de estado em duas fases (`validate_invariants` -> `assert_preconditions` -> `evaluated.to_snapshot()`).
  - `src/py_sdd_toolkit/app/base/use_case/next_action.py` — `NextActionValidator`, colaborador *callable* responsável por validar `NextAction | None` contra `action_registry` (`NextActionValidatorPort`) e `skill_registry` (`SkillValidatorPort`) e retornar o `NextAction` validado.
  - `src/py_sdd_toolkit/app/base/use_case/lifo_stack.py` — `LifoStack(Generic[TItem])`, pilha LIFO encapsulada (`__slots__ = ("__items",)` com apenas `push`, `pop` e `is_empty`), sem acesso aleatório ou mutação fora de ordem.
  - `src/py_sdd_toolkit/app/base/use_case/command_executor.py` — `CommandExecutor`, colaborador *callable* que executa `BaseCommand`, compõe `LifoStack[BaseCommand[Any, Any]]` como pilha LIFO fixa dos `BaseCommand` concluídos e oferece `rollback() -> tuple[WarningItem, ...]` idempotente com *dispatch* explícito capturando `IrreversibleCommandError` (`ROLLBACK_IRREVERSIBLE` + `LoggerPort.warning`) e falhas inesperadas no `undo()` (`ROLLBACK_FAILED` + `LoggerPort.exception`).
  - `src/py_sdd_toolkit/app/base/use_case/error_handler.py` — `UseCaseErrorHandler`, colaborador *callable* que traduz `ApplicationError` (validando `exc.next_action` via `NextActionValidator`) e `Exception` inesperada (registrando via `LoggerPort.exception` e gerando `ExecutionResultFactory.failed` com `ErrorCode.INTERNAL_ERROR`) em `ExecutionResult`.
  - `src/py_sdd_toolkit/app/base/use_case/base.py` — `BaseUseCase(ABC, Generic[TInput, TOutput])` compondo `UseCaseLoggerFactory`, `StatePreconditionValidator`, `NextActionValidator`, `CommandExecutor` e `UseCaseErrorHandler` via métodos `_build_*`, dependendo apenas dos ports (`StateValidatorPort`, `NextActionValidatorPort`, `SkillValidatorPort`, `LoggerPort`), com `run()` restrito ao *dispatch* limpo para `_execute_action()` e `_handle_error()`, além do wrapper `_build_and_validate_next_action()`.
  - `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator(ABC, Generic[TInput, TOutput])` com `create_use_case()` abstrato e `execute(input_dto)` criando nova instância limpa de `BaseUseCase` por execução.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `BaseUseCase`, `BaseOrchestrator`, `LoggerPort`, `NextActionValidatorPort` e `SkillValidatorPort`.

## 5. Contratos e Snippets de Referência

### `app/base/use_case/logger.py`
```python
from collections.abc import Callable
from enum import StrEnum
import logging
import sys

from py_sdd_toolkit.app.error_handling.exceptions import InternalApplicationError


class LoggerType(StrEnum):
    STDERR = "stderr"
    NULL = "null"
    PROPAGATE = "propagate"


class UseCaseLoggerFactory:
    @classmethod
    def create(
        cls,
        name: str,
        logger_type: LoggerType = LoggerType.STDERR,
    ) -> logging.Logger:
        builders: dict[LoggerType, Callable[[logging.Logger, LoggerType], logging.Logger]] = {
            LoggerType.STDERR: cls._configure_stderr,
            LoggerType.NULL: cls._configure_null,
            LoggerType.PROPAGATE: cls._configure_propagate,
        }
        builder = builders.get(logger_type)
        if builder is None:
            raise InternalApplicationError(f"Tipo de logger não suportado: '{logger_type}'.")
        logger = logging.getLogger(name)
        logger.handlers.clear()
        return builder(logger, logger_type)

    @staticmethod
    def _assert_logger_type(actual: LoggerType, expected: LoggerType) -> None:
        if actual is not expected:
            raise InternalApplicationError(
                f"Tipo de logger incompatível: esperado '{expected}', recebido '{actual}'."
            )

    @classmethod
    def _configure_stderr(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.STDERR)
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
        logger.propagate = True
        return logger

    @classmethod
    def _configure_null(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.NULL)
        logger.addHandler(logging.NullHandler())
        logger.propagate = False
        return logger

    @classmethod
    def _configure_propagate(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.PROPAGATE)
        logger.propagate = True
        return logger
```

### `app/base/use_case/ports.py`
```python
from typing import Protocol

from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.results.models.next_action import NextAction


class LoggerPort(Protocol):
    def warning(self, msg: object, *args: object) -> None: ...
    def exception(self, msg: object, *args: object) -> None: ...


class NextActionValidatorPort(Protocol):
    def validate_next_action(self, next_action: NextAction) -> None: ...


class SkillValidatorPort(Protocol):
    def validate_skill(self, skill: SkillDescriptor) -> None: ...
```

### `app/base/use_case/state_validator.py`
```python
from py_sdd_toolkit.app.error_handling.exceptions import InternalApplicationError
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.app.state.ports import StateValidatorPort


class StatePreconditionValidator:
    def __init__(
        self,
        *,
        required_states: tuple[type[AbstractState], ...],
        state_validator: StateValidatorPort | None = None,
        initial_state: AbstractState | None = None,
    ) -> None:
        self._required_states = required_states
        self._state_validator = state_validator
        self._initial_state = self._resolve_initial_state(initial_state)

    @staticmethod
    def _resolve_initial_state(initial_state: AbstractState | None) -> AbstractState:
        if initial_state is not None:
            return initial_state
        return NeutralState()

    def __call__(self, context: WorkflowContext, *, action: str) -> StateSnapshot:
        if self._required_states == (NeutralState,):
            return self._initial_state.to_snapshot()
        if self._state_validator is None:
            raise InternalApplicationError(
                f"StateValidatorPort ausente para ação com pré-condições: '{action}'."
            )
        self._state_validator.validate_invariants(context)
        evaluated = self._state_validator.assert_preconditions(context, self._required_states)
        return evaluated.to_snapshot()
```

### `app/base/use_case/next_action.py`
```python
from py_sdd_toolkit.app.base.use_case.ports import NextActionValidatorPort, SkillValidatorPort
from py_sdd_toolkit.app.results.models.next_action import NextAction


class NextActionValidator:
    def __init__(
        self,
        *,
        action_registry: NextActionValidatorPort | None = None,
        skill_registry: SkillValidatorPort | None = None,
    ) -> None:
        self._action_registry = action_registry
        self._skill_registry = skill_registry

    def __call__(self, next_action: NextAction | None) -> NextAction | None:
        if next_action is None:
            return None
        if self._action_registry is not None:
            self._action_registry.validate_next_action(next_action)
        if next_action.skill is not None and self._skill_registry is not None:
            self._skill_registry.validate_skill(next_action.skill)
        return next_action
```

### `app/base/use_case/lifo_stack.py`
```python
from typing import Generic, TypeVar

TItem = TypeVar("TItem")


class LifoStack(Generic[TItem]):
    __slots__ = ("__items",)

    def __init__(self) -> None:
        self.__items: list[TItem] = []

    def push(self, item: TItem) -> None:
        self.__items.append(item)

    def pop(self) -> TItem | None:
        if not self.__items:
            return None
        return self.__items.pop()

    def is_empty(self) -> bool:
        return not self.__items
```

### `app/base/use_case/command_executor.py`
```python
from typing import Any, TypeVar

from py_sdd_toolkit.app.base.use_case.lifo_stack import LifoStack
from py_sdd_toolkit.app.base.use_case.ports import LoggerPort
from py_sdd_toolkit.app.commands.base import BaseCommand
from py_sdd_toolkit.app.commands.exceptions import IrreversibleCommandError
from py_sdd_toolkit.app.results.models.warning import WarningItem

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


class CommandExecutor:
    def __init__(
        self,
        *,
        logger: LoggerPort,
        stack: LifoStack[BaseCommand[Any, Any]] | None = None,
    ) -> None:
        self._logger = logger
        self.__executed_commands = self._build_stack(stack)

    @staticmethod
    def _build_stack(
        stack: LifoStack[BaseCommand[Any, Any]] | None,
    ) -> LifoStack[BaseCommand[Any, Any]]:
        if stack is not None:
            return stack
        return LifoStack()

    def __call__(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        output = command.execute(cmd_input)
        self.__executed_commands.push(command)
        return output

    def rollback(self) -> tuple[WarningItem, ...]:
        warnings: list[WarningItem] = []
        while (command := self.__executed_commands.pop()) is not None:
            warning = self._undo_command(command)
            if warning is not None:
                warnings.append(warning)
        return tuple(warnings)

    def _undo_command(self, command: BaseCommand[Any, Any]) -> WarningItem | None:
        try:
            command.undo()
        except IrreversibleCommandError as exc:
            return self._handle_irreversible_command(command, exc)
        except Exception as exc:
            return self._handle_rollback_failure(command, exc)
        return None

    def _handle_irreversible_command(
        self,
        command: BaseCommand[Any, Any],
        exc: IrreversibleCommandError,
    ) -> WarningItem:
        command_name = type(command).__name__
        self._logger.warning("Rollback ignorado para comando irreversível: %s", command_name)
        return WarningItem(
            code="ROLLBACK_IRREVERSIBLE",
            message=exc.message,
            target=command_name,
        )

    def _handle_rollback_failure(
        self,
        command: BaseCommand[Any, Any],
        exc: Exception,
    ) -> WarningItem:
        command_name = type(command).__name__
        self._logger.exception("Falha no rollback de %s", command_name)
        return WarningItem(
            code="ROLLBACK_FAILED",
            message=str(exc),
            target=command_name,
        )
```

### `app/base/use_case/error_handler.py`
```python
from typing import Never

from py_sdd_toolkit.app.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.app.base.use_case.ports import LoggerPort
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class UseCaseErrorHandler:
    def __init__(
        self,
        *,
        logger: LoggerPort,
        next_action_validator: NextActionValidator,
    ) -> None:
        self._logger = logger
        self._next_action_validator = next_action_validator

    def __call__(
        self,
        *,
        action: str,
        exc: Exception,
        context: WorkflowContext,
        state: StateSnapshot,
        warnings: tuple[WarningItem, ...],
    ) -> ExecutionResult[Never]:
        match exc:
            case ApplicationError():
                return self._handle_application_error(action, exc, context, state, warnings)
            case _:
                return self._handle_unexpected_error(action, exc, context, state, warnings)

    def _handle_application_error(
        self,
        action: str,
        exc: ApplicationError,
        context: WorkflowContext,
        state: StateSnapshot,
        warnings: tuple[WarningItem, ...],
    ) -> ExecutionResult[Never]:
        next_action = self._next_action_validator(exc.next_action)
        return ExecutionResult[Never](
            status=exc.status,
            action=action,
            error=ExecutionError(
                code=exc.code,
                message=exc.message,
                violations=exc.violations,
                log_path=exc.log_path,
            ),
            warnings=warnings,
            next_action=next_action,
            context=context,
            state=state,
        )

    def _handle_unexpected_error(
        self,
        action: str,
        exc: Exception,
        context: WorkflowContext,
        state: StateSnapshot,
        warnings: tuple[WarningItem, ...],
    ) -> ExecutionResult[Never]:
        self._logger.exception("Erro interno inesperado em '%s'", action)
        return ExecutionResultFactory.failed(
            action=action,
            error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
            warnings=warnings,
            context=context,
            state=state,
        )
```

### `app/base/use_case/base.py`
```python
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, Generic, TypeVar, final

from py_sdd_toolkit.app.base.use_case.command_executor import CommandExecutor
from py_sdd_toolkit.app.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.app.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.app.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.app.base.use_case.ports import (
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.app.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.app.commands.base import BaseCommand
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.app.state.ports import StateValidatorPort

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")
TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


class BaseUseCase(ABC, Generic[TInput, TOutput]):
    """Template base para execução determinística de casos de uso da camada app/.

    Contrato para subclasses concretas:
    - Obrigatório implementar (enforced por ABC + mypy --strict):
      - `action` (`@property`): nome canônico da ação.
      - `_execute(input_dto)`: lógica do caso de uso, executando passos atômicos
        via `self._run_command(...)`.
    - Opcional sobrescrever (ganchos com padrão seguro):
      - `required_states`: pré-condições de estado (padrão `(NeutralState,)`).
      - `_resolve_context(input_dto)`: contexto do fluxo (padrão `WorkflowContext()`).
      - `_build_next_action(output)`: próximo passo sugerido (padrão `None`).
    - Não sobrescrever (`@final`):
      - `run(input_dto)` e `__call__(input_dto)`: protegem o ciclo de vida completo
        (validação de estado, rollback LIFO, validação de next_action e error handler).
    """

    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    @property
    @abstractmethod
    def action(self) -> str: ...

    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None = None,
        action_registry: NextActionValidatorPort | None = None,
        skill_registry: SkillValidatorPort | None = None,
        logger: LoggerPort | None = None,
        logger_type: LoggerType = LoggerType.STDERR,
        initial_state: AbstractState | None = None,
    ) -> None:
        self._initial_state = self._build_initial_state(initial_state)
        self._logger = self._build_logger(logger, logger_type)
        self._state_precondition_validator = self._build_state_precondition_validator(
            state_validator, self._initial_state
        )
        self._next_action_validator = self._build_next_action_validator(
            action_registry, skill_registry
        )
        self._command_executor = self._build_command_executor(self._logger)
        self._error_handler = self._build_error_handler(
            self._logger, self._next_action_validator
        )
        self._warnings: list[WarningItem] = []
        self._state_snapshot: StateSnapshot = self._initial_state.to_snapshot()

    def _build_initial_state(self, initial_state: AbstractState | None) -> AbstractState:
        if initial_state is not None:
            return initial_state
        return NeutralState()

    def _build_logger(
        self,
        logger: LoggerPort | None,
        logger_type: LoggerType,
    ) -> LoggerPort:
        if logger is not None:
            return logger
        logger_name = f"{type(self).__module__}.{type(self).__qualname__}"
        return UseCaseLoggerFactory.create(logger_name, logger_type=logger_type)

    def _build_state_precondition_validator(
        self,
        state_validator: StateValidatorPort | None,
        initial_state: AbstractState,
    ) -> StatePreconditionValidator:
        return StatePreconditionValidator(
            required_states=self.required_states,
            state_validator=state_validator,
            initial_state=initial_state,
        )

    def _build_next_action_validator(
        self,
        action_registry: NextActionValidatorPort | None,
        skill_registry: SkillValidatorPort | None,
    ) -> NextActionValidator:
        return NextActionValidator(
            action_registry=action_registry,
            skill_registry=skill_registry,
        )

    def _build_command_executor(self, logger: LoggerPort) -> CommandExecutor:
        return CommandExecutor(logger=logger)

    def _build_error_handler(
        self,
        logger: LoggerPort,
        next_action_validator: NextActionValidator,
    ) -> UseCaseErrorHandler:
        return UseCaseErrorHandler(
            logger=logger,
            next_action_validator=next_action_validator,
        )

    def _run_command(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        return self._command_executor(command, cmd_input)

    def rollback(self) -> None:
        self._warnings.extend(self._command_executor.rollback())

    def _resolve_context(self, input_dto: TInput) -> WorkflowContext:
        return WorkflowContext()

    def _build_next_action(self, output: TOutput) -> NextAction | None:
        return None

    @abstractmethod
    def _execute(self, input_dto: TInput) -> TOutput: ...

    @final
    def __call__(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        return self.run(input_dto)

    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        context = self._resolve_context(input_dto)
        self._state_snapshot = self._initial_state.to_snapshot()
        try:
            return self._execute_action(input_dto, context)
        except Exception as exc:
            return self._handle_error(exc, context)

    def _execute_action(
        self,
        input_dto: TInput,
        context: WorkflowContext,
    ) -> ExecutionResult[TOutput]:
        self._state_snapshot = self._state_precondition_validator(context, action=self.action)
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

    def _build_and_validate_next_action(self, output: TOutput) -> NextAction | None:
        return self._next_action_validator(self._build_next_action(output))

    def _handle_error(
        self,
        exc: Exception,
        context: WorkflowContext,
    ) -> ExecutionResult[TOutput]:
        self.rollback()
        return self._error_handler(
            action=self.action,
            exc=exc,
            context=context,
            state=self._state_snapshot,
            warnings=tuple(self._warnings),
        )
```

### `app/base/use_case/__init__.py`
```python
from py_sdd_toolkit.app.base.use_case.base import BaseUseCase
from py_sdd_toolkit.app.base.use_case.command_executor import CommandExecutor
from py_sdd_toolkit.app.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.app.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.app.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.app.base.use_case.ports import (
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.app.base.use_case.state_validator import StatePreconditionValidator

__all__ = [
    "BaseUseCase",
    "CommandExecutor",
    "LoggerPort",
    "LoggerType",
    "NextActionValidator",
    "NextActionValidatorPort",
    "SkillValidatorPort",
    "StatePreconditionValidator",
    "UseCaseErrorHandler",
    "UseCaseLoggerFactory",
]
```

### `app/base/orchestrator.py`
```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.app.base.use_case import BaseUseCase
from py_sdd_toolkit.app.results.execution import ExecutionResult

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseOrchestrator(ABC, Generic[TInput, TOutput]):
    """Fábrica de instâncias limpas de BaseUseCase por execução.

    Cada caso de uso concreto define sua própria subclasse de BaseOrchestrator,
    recebendo dependências no __init__ (via BaseContainer ou doubles de teste)
    para instanciar um BaseUseCase novo e sem estado residual a cada chamada.
    """

    @abstractmethod
    def create_use_case(self) -> BaseUseCase[TInput, TOutput]:
        """Instancia um novo BaseUseCase usando as dependências injetadas no orquestrador.

        Não recebe parâmetros porque as dependências do caso de uso já são mantidas
        na própria subclasse concreta do orquestrador, isolando quem chama execute()
        dos detalhes internos de montagem do UseCase.
        """

    def execute(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        use_case = self.create_use_case()
        return use_case.run(input_dto)
```

## 6. Critérios Objetivos de Conclusão
1. Cada chamada a `BaseOrchestrator.execute()` instancia um novo `BaseUseCase` sem estado residual entre chamadas.
2. `BaseUseCase.run()` com `required_states = (NeutralState,)` executa sem exigir `state_validator` e preenche `state` com `NeutralState().to_snapshot()`; com estados não neutros, falha com `ERROR`/`INTERNAL_ERROR` se `state_validator` estiver ausente e aplica Fase 1 (`CORRUPTED`) antes de Fase 2 (`BLOCKED`).
3. Falha durante `_execute()` aciona `rollback()` via `CommandExecutor`, desempilhando todos os `BaseCommand` concluídos em ordem LIFO e invocando `command.undo()` polimorficamente: `IrreversibleCommand` lança `IrreversibleCommandError`, capturado explicitamente gerando `WarningItem(code="ROLLBACK_IRREVERSIBLE")` + `LoggerPort.warning` sem interromper o rollback dos comandos anteriores; falhas inesperadas durante `undo()` geram `WarningItem(code="ROLLBACK_FAILED")` + `LoggerPort.exception` sem sobrescrever o erro original; `rollback()` é idempotente.
4. Exceções não herdadas de `ApplicationError` escapando de `_execute()` são convertidas em `ExecutionResult` com `status = ERROR` e `error.code = INTERNAL_ERROR`, registrando log via logger obtido de `UseCaseLoggerFactory` (`LoggerType.STDERR`, `NULL` e `PROPAGATE`).
5. `next_action` presente no resultado (sucesso ou `ApplicationError`) é validado via `NextActionValidator` contra `action_registry` (`NextActionValidatorPort`) e `skill_registry` (`SkillValidatorPort`, satisfeito estruturalmente por `SkillRegistry`) quando configurados; `logging.Logger` retornado por `UseCaseLoggerFactory` satisfaz `LoggerPort` sob `mypy --strict`.
6. A fachada `app/base/use_case/__init__.py` reexporta os contratos públicos preservando os imports de `py_sdd_toolkit.app.base.use_case`, `py_sdd_toolkit.app.base` e `py_sdd_toolkit.app`.
7. Cobertura de 6 a 10 testes unitários em `tests/app/base/` com `ruff` e `mypy --strict` limpos.
