# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Conversão de exceção em resposta da CLI."""

from typing import Never

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.state.base import NeutralState
from py_sdd_toolkit.application.state.models import WorkflowContext


def build_error_result(command: str, exc: Exception) -> ExecutionResult[Never]:
    """Converte qualquer exceção no resultado de erro do comando informado."""
    if not isinstance(exc, ApplicationError):
        return ExecutionResult[Never](
            status=ResultStatus.ERROR,
            action=command,
            error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
        )
    return ExecutionResult[Never](
        status=exc.status,
        action=command,
        error=ExecutionError(
            code=exc.code,
            message=exc.message,
            violations=exc.violations,
            log_path=exc.log_path,
        ),
        warnings=exc.warnings,
        next_action=exc.next_action,
        context=exc.context or WorkflowContext(),
        state=exc.state or NeutralState().to_snapshot(),
    )
