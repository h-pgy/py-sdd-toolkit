"""Modelos imutaveis do runner CLI."""

from collections.abc import Callable

from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliModeSpec:
    """Especificacao de streams e politica de erro por modo CLI."""

    def __init__(
        self,
        io_factory: Callable[[], CliIO],
        force_json_errors: bool = False,
    ) -> None:
        raise NotImplementedError
