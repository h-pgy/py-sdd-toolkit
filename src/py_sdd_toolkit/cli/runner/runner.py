"""Executor de invocacao isolada da CLI."""

from collections.abc import Callable, Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliIO, CliRouter
from py_sdd_toolkit.cli.runner.ports import CliBootstrapErrorHandlerProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliRunner:
    """Stub minimo do executor de invocacao CLI."""

    def __init__(
        self,
        *,
        mode: CliMode,
        router_factory: Callable[[], CliRouter],
        io_factory: Callable[[], CliIO],
        error_handler: CliBootstrapErrorHandlerProtocol,
        force_json_errors: bool = False,
    ) -> None:
        raise NotImplementedError

    def __call__(self, argv: Sequence[str] | None = None) -> int:
        raise NotImplementedError
