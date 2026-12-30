# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
"""Colaborador callable para tradução de erros de BaseUseCase em ExecutionResult."""

from typing import Never

from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.ports import LoggerPort
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


class UseCaseErrorHandler:
    """Traduz ApplicationError e exceções inesperadas em ExecutionResult."""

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
        next_action, extra = self._next_action_validator(exc.next_action)
        return ExecutionResult[Never](
            status=exc.status,
            action=action,
            error=ExecutionError(
                code=exc.code,
                message=exc.message,
                violations=exc.violations,
                log_path=exc.log_path,
            ),
            warnings=(*warnings, *extra),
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
