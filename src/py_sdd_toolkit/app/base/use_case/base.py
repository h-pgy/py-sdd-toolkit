"""Template base para execucao deterministica de casos de uso da camada app/."""

from __future__ import annotations

from typing import ClassVar, Generic, TypeVar

from py_sdd_toolkit.app.base.use_case.logger import LoggerType
from py_sdd_toolkit.app.base.use_case.ports import (
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.app.commands.base import BaseCommand
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.ports import StateValidatorPort

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")
TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class BaseUseCase(Generic[TInput, TOutput]):
    """Stub minimo do template base de casos de uso."""

    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @property
    def action(self) -> str:
        raise NotImplementedError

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
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _run_command(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def rollback(self) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _resolve_context(self, input_dto: TInput) -> WorkflowContext:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _build_next_action(self, output: TOutput) -> NextAction | None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _execute(self, input_dto: TInput) -> TOutput:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        raise NotImplementedError
