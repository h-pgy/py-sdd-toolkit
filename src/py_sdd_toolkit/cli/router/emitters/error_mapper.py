"""Tradutor único de ApplicationError para ExecutionResult."""

from typing import Never

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.execution import ExecutionResult


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
def map_application_error(action: str, exc: ApplicationError) -> ExecutionResult[Never]:
    """Stub mínimo de map_application_error para fase Red."""
    raise NotImplementedError
