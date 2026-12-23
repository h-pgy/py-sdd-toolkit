"""Tradutor único de ApplicationError para ExecutionResult."""

from typing import Never

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.status import ResultStatus


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
def map_application_error(action: str, exc: ApplicationError) -> ExecutionResult[Never]:
    """Traduz ApplicationError em ExecutionResult preservando status, metadados e next_action."""
    error = ExecutionError(
        code=exc.code,
        message=exc.message,
        violations=exc.violations,
        log_path=exc.log_path,
    )
    if exc.status == ResultStatus.CORRUPTED:
        return ExecutionResultFactory.corrupted(
            action=action,
            error=error,
            next_action=exc.next_action,
        )
    if exc.status == ResultStatus.ERROR:
        return ExecutionResultFactory.failed(
            action=action,
            error=error,
            next_action=exc.next_action,
        )
    return ExecutionResultFactory.blocked(
        action=action,
        error=error,
        next_action=exc.next_action,
    )
