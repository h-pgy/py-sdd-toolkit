"""Colaborador callable para traducao de erros de BaseUseCase em ExecutionResult."""

from typing import Never

from py_sdd_toolkit.app.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.app.base.use_case.ports import LoggerPort
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class UseCaseErrorHandler:
    """Traduz ApplicationError e excecoes inesperadas em ExecutionResult."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(
        self,
        *,
        logger: LoggerPort,
        next_action_validator: NextActionValidator,
    ) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(
        self,
        *,
        action: str,
        exc: Exception,
        context: WorkflowContext,
        state: StateSnapshot,
        warnings: tuple[WarningItem, ...],
    ) -> ExecutionResult[Never]:
        raise NotImplementedError
