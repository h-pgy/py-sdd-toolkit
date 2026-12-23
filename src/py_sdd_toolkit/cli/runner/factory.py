"""Fabrica composicional de CliRunner por modo CLI."""

from collections.abc import Callable, Mapping

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliRouter
from py_sdd_toolkit.cli.runner.models import CliModeSpec
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliRunnerFactory:
    """Stub minimo da fabrica de CliRunner."""

    def __init__(
        self,
        *,
        mode_specs: Mapping[CliMode, CliModeSpec] | None = None,
        context_factory: Callable[[], SharedContext] | None = None,
        router_factory: Callable[[], CliRouter] | None = None,
        error_handler: CliBootstrapErrorHandlerProtocol | None = None,
    ) -> None:
        raise NotImplementedError

    def create(self, mode: CliMode) -> CliRunnerProtocol:
        raise NotImplementedError
