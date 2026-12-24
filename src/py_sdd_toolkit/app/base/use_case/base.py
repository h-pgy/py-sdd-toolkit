"""Template base para execução determinística de casos de uso da camada app/."""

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


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @property
    @abstractmethod
    def action(self) -> str: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_initial_state(self, initial_state: AbstractState | None) -> AbstractState:
        if initial_state is not None:
            return initial_state
        return NeutralState()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_logger(
        self,
        logger: LoggerPort | None,
        logger_type: LoggerType,
    ) -> LoggerPort:
        if logger is not None:
            return logger
        logger_name = f"{type(self).__module__}.{type(self).__qualname__}"
        return UseCaseLoggerFactory.create(logger_name, logger_type=logger_type)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_next_action_validator(
        self,
        action_registry: NextActionValidatorPort | None,
        skill_registry: SkillValidatorPort | None,
    ) -> NextActionValidator:
        return NextActionValidator(
            action_registry=action_registry,
            skill_registry=skill_registry,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_command_executor(self, logger: LoggerPort) -> CommandExecutor:
        return CommandExecutor(logger=logger)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_error_handler(
        self,
        logger: LoggerPort,
        next_action_validator: NextActionValidator,
    ) -> UseCaseErrorHandler:
        return UseCaseErrorHandler(
            logger=logger,
            next_action_validator=next_action_validator,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _run_command(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        return self._command_executor(command, cmd_input)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def rollback(self) -> None:
        self._warnings.extend(self._command_executor.rollback())

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _resolve_context(self, input_dto: TInput) -> WorkflowContext:
        return WorkflowContext()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_next_action(self, output: TOutput) -> NextAction | None:
        return None

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @abstractmethod
    def _execute(self, input_dto: TInput) -> TOutput: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @final
    def __call__(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        return self.run(input_dto)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        context = WorkflowContext()
        self._state_snapshot = self._initial_state.to_snapshot()
        try:
            context = self._resolve_context(input_dto)
            return self._execute_action(input_dto, context)
        except Exception as exc:
            return self._handle_error(exc, context)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/16_bugfix_use_case_lifecycle/TASK.md
    def _update_state_snapshot(self, snapshot: StateSnapshot) -> None:
        self._state_snapshot = snapshot

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_and_validate_next_action(self, output: TOutput) -> NextAction | None:
        return self._next_action_validator(self._build_next_action(output))

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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
