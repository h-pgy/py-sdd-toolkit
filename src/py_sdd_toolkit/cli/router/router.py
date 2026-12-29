# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Roteador CLI dual puro por composição."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


class CliRouter:
    """Despacha comandos CLI por modo sobre um registry extensível de dispatchers."""

    def __init__(self, *, dispatchers: Mapping[CliMode, CliModeDispatcherProtocol]) -> None:
        self._dispatchers: dict[CliMode, CliModeDispatcherProtocol] = dict(dispatchers)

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
