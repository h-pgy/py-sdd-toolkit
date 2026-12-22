"""Modelos basilares da camada CLI."""

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType

from py_sdd_toolkit.app.results.status import ResultStatus


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class CliMode(StrEnum):
    """Modo de operação da interface de linha de comando."""

    HUMAN = "human"
    AGENT = "agent"


STATUS_TO_EXIT_CODE: Mapping[ResultStatus, int] = MappingProxyType(
    {
        ResultStatus.OK: 0,
        ResultStatus.BLOCKED: 1,
        ResultStatus.CORRUPTED: 2,
        ResultStatus.ERROR: 3,
    }
)
