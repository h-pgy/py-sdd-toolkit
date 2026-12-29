# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Tradutor único de ApplicationError para ExecutionResult."""

from typing import Never

from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.status import ResultStatus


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
