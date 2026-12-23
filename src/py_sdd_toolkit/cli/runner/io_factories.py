"""Fábricas de CliIO e registro padrão de modos CLI."""

import sys
from collections.abc import Mapping
from types import MappingProxyType

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.runner.models import CliModeSpec


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def build_human_io() -> CliIO:
    """Constrói CliIO para o modo humano com NullStdin padrão."""
    return CliIO(stdout=sys.stdout, stderr=sys.stderr)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def build_agent_io() -> CliIO:
    """Constrói CliIO para o modo agente com streams completos do processo."""
    return CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)


DEFAULT_MODE_SPECS: Mapping[CliMode, CliModeSpec] = MappingProxyType(
    {
        CliMode.HUMAN: CliModeSpec(io_factory=build_human_io, force_json_errors=False),
        CliMode.AGENT: CliModeSpec(io_factory=build_agent_io, force_json_errors=True),
    }
)
