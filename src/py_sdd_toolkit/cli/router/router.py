"""Roteador CLI dual puro por composição."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliRouter:
    """Despacha comandos CLI por modo sobre um registry extensível de dispatchers."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(self, *, dispatchers: Mapping[CliMode, CliModeDispatcherProtocol]) -> None:
        self._dispatchers: dict[CliMode, CliModeDispatcherProtocol] = dict(dispatchers)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def dispatch(
        self,
        mode: CliMode,
        argv: Sequence[str],
        *,
        io: CliIO | None = None,
    ) -> int:
        dispatcher = self._dispatchers.get(mode)
        if dispatcher is None:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Modo CLI não suportado: {mode.value}.",
            )
        return dispatcher(argv, io=io or CliIO())
