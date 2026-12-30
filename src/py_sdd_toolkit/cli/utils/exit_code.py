# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Resolução de exit_code da camada CLI."""

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE


def resolve_exit_code(status: ResultStatus) -> int:
    """Resolve o código de saída da CLI para um ResultStatus."""
    return STATUS_TO_EXIT_CODE[status]
