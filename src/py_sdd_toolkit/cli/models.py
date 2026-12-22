"""Modelos basilares da camada CLI (stubs TDD)."""

from collections.abc import Mapping
from enum import StrEnum

from py_sdd_toolkit.app.results.status import ResultStatus


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class CliMode(StrEnum):
    """Stub de modo de operação da CLI."""

    HUMAN = "_stub_human"
    AGENT = "_stub_agent"


STATUS_TO_EXIT_CODE: Mapping[ResultStatus, int] = {}
