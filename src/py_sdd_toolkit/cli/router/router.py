"""Roteador CLI dual puro por composição."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliRouter:
    """Stub mínimo de CliRouter para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(self, *, dispatchers: Mapping[CliMode, CliModeDispatcherProtocol]) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def dispatch(
        self,
        mode: CliMode,
        argv: Sequence[str],
        *,
        io: CliIO | None = None,
    ) -> int:
        raise NotImplementedError
