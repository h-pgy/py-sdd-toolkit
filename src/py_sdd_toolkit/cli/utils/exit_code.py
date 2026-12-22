"""Resolução de exit_code da camada CLI."""

from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def resolve_exit_code(status: ResultStatus) -> int:
    """Resolve o código de saída da CLI para um ResultStatus."""
    return STATUS_TO_EXIT_CODE[status]
