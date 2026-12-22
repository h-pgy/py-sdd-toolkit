"""Formatador de resultado para leitura humana no terminal (stub TDD)."""

from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class HumanResultFormatter:
    """Stub do formatador textual humano."""

    def __init__(self, *, next_action_formatter: NextActionFormatter | None = None) -> None:
        self._next_action_formatter = next_action_formatter

    def __call__(self, result: ResultProtocol[Any]) -> str:
        raise NotImplementedError
