"""Binding de comando do modo agente da CLI."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.models import CliMode


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def _default_parse_agent_args(raw_payload: str) -> str | Mapping[str, Any]:
    return raw_payload


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def _default_agent_renderer() -> ResultFormatterProtocol:
    return JsonResultFormatter(mode=CliMode.AGENT)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
@dataclass(frozen=True)
class CliAgentCommandBinding:
    """Binding imutável de parsing de payload e renderização no modo agente."""

    action: str
    parse_args: Callable[[str], str | Mapping[str, Any]] = _default_parse_agent_args
    render: ResultFormatterProtocol = field(default_factory=_default_agent_renderer)
