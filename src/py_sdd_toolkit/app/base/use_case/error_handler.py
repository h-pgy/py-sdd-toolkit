"""Colaborador callable para tradução de erros de BaseUseCase em ExecutionResult."""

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


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class UseCaseErrorHandler:
    """Traduz ApplicationError e exceções inesperadas em ExecutionResult."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(
        self,
        *,
        logger: LoggerPort,
        next_action_validator: NextActionValidator,
    ) -> None:
        self._logger = logger
        self._next_action_validator = next_action_validator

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
        match exc:
            case ApplicationError():
                return self._handle_application_error(action, exc, context, state, warnings)
            case _:
                return self._handle_unexpected_error(action, exc, context, state, warnings)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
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
