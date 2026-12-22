"""Binding de comando do modo agente da CLI (stub TDD)."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def _default_parse_agent_args(raw_payload: str) -> str | Mapping[str, Any]:
    raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def _default_agent_renderer() -> ResultFormatterProtocol:
    raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
@dataclass
class CliAgentCommandBinding:
    """Stub de binding de comando agente."""

    action: str
    parse_args: Callable[[str], str | Mapping[str, Any]] = _default_parse_agent_args
    render: ResultFormatterProtocol = field(default_factory=_default_agent_renderer)
