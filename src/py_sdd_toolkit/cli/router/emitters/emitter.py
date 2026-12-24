"""Emissor composicional de resultados e erros da CLI."""

from typing import Any

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.emitters.error_mapper import map_application_error
from py_sdd_toolkit.cli.router.ports import CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol
from py_sdd_toolkit.cli.utils import resolve_exit_code


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliResultEmitter(CliResultEmitterProtocol):
    """Compõe formatters e writers para emitir resultados e erros com exit_code."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(
        self,
        *,
        default_formatter: ResultFormatterProtocol,
        error_formatter: ResultFormatterProtocol,
        result_writer: StreamWriterProtocol,
        error_writer: StreamWriterProtocol,
    ) -> None:
        self._default_formatter = default_formatter
        self._error_formatter = error_formatter
        self._result_writer = result_writer
        self._error_writer = error_writer

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int:
        if not result.is_ok:
            self._error_writer(self._error_formatter(result), io=io)
            return resolve_exit_code(result.status)
        formatter = renderer or self._default_formatter
        self._result_writer(formatter(result), io=io)
        return resolve_exit_code(result.status)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def emit_error(self, action: str, exc: ApplicationError, *, io: CliIO) -> int:
        result = map_application_error(action, exc)
        self._error_writer(self._error_formatter(result), io=io)
        return resolve_exit_code(result.status)
