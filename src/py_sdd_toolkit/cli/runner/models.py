"""Modelos imutáveis do runner CLI."""

from collections.abc import Callable
from dataclasses import dataclass

from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
@dataclass(frozen=True)
class CliModeSpec:
    """Especificação de streams e política de erro por modo CLI."""

    io_factory: Callable[[], CliIO]
    force_json_errors: bool = False
