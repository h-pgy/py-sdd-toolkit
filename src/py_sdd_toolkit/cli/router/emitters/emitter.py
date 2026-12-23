"""Emissor composicional de resultados e erros da CLI."""

from typing import Any

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.ports import CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliResultEmitter(CliResultEmitterProtocol):
    """Stub mínimo de CliResultEmitter para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(
        self,
        *,
        default_formatter: ResultFormatterProtocol,
        error_formatter: ResultFormatterProtocol,
        result_writer: StreamWriterProtocol,
        error_writer: StreamWriterProtocol,
    ) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def emit_error(self, action: str, exc: ApplicationError, *, io: CliIO) -> int:
        raise NotImplementedError
