"""Fabricas de CliIO e registro padrao de modos CLI."""

from collections.abc import Mapping

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.runner.models import CliModeSpec


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def build_human_io() -> CliIO:
    raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def build_agent_io() -> CliIO:
    raise NotImplementedError


DEFAULT_MODE_SPECS: Mapping[CliMode, CliModeSpec] = {}
