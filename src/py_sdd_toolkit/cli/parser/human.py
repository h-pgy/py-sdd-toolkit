"""Binding de comando do modo humano da CLI (stub TDD)."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def _default_parse_human_args(_args: Sequence[str]) -> Mapping[str, Any]:
    raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
@dataclass
class CliHumanCommandBinding:
    """Stub de binding de comando humano."""

    action: str
    parse_args: Callable[[Sequence[str]], Mapping[str, Any]] = _default_parse_human_args
    render: ResultFormatterProtocol = field(default_factory=HumanResultFormatter)
