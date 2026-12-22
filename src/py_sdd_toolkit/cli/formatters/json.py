"""Formatador de resultado para envelope JSON ACI (stub TDD)."""

from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction, JsonEnvelope
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class JsonResultFormatter:
    """Stub do formatador JSON ACI."""

    def __init__(
        self,
        *,
        mode: CliMode,
        next_action_formatter: NextActionFormatter | None = None,
    ) -> None:
        self._mode = mode
        self._next_action_formatter = next_action_formatter

    def solve_next_action(self, result: ResultProtocol[Any]) -> FormattedNextAction | None:
        raise NotImplementedError

    def build_envelope(self, result: ResultProtocol[Any]) -> JsonEnvelope:
        raise NotImplementedError

    def __call__(self, result: ResultProtocol[Any]) -> str:
        raise NotImplementedError
