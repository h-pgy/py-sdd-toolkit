# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Modelos basilares da camada CLI."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import TextIO

from py_sdd_toolkit.application.enums import ResultStatus


class CliMode(StrEnum):
    """Modo de operação da interface de linha de comando."""

    HUMAN = "human"
    AGENT = "agent"


@dataclass(frozen=True)
class CliIO:
    """Os três streams de uma chamada da CLI."""

    stdin: TextIO | None  # None: stdin fechado
    stdout: TextIO
    stderr: TextIO


STATUS_TO_EXIT_CODE: Mapping[ResultStatus, int] = MappingProxyType(
    {
        ResultStatus.OK: 0,
        ResultStatus.BLOCKED: 1,
        ResultStatus.CORRUPTED: 2,
        ResultStatus.ERROR: 3,
    }
)
