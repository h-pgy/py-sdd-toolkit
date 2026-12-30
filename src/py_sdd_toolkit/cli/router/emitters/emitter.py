# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Emissor composicional de resultados e erros da CLI."""

import traceback
from typing import Any

from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.formatters.error import build_error_result
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.ports import CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol
from py_sdd_toolkit.cli.utils import resolve_exit_code


class CliResultEmitter(CliResultEmitterProtocol):
    """Compõe formatters e writers para emitir resultados e erros com exit_code."""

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

    def emit_result(
        self,
        result: ExecutionResult[Any],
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

    def emit_error(self, action: str, exc: Exception, *, io: CliIO) -> int:
        if not isinstance(exc, ApplicationError):
            traceback.print_exception(exc, file=io.stderr)
        result = build_error_result(action, exc)
        self._error_writer(self._error_formatter(result), io=io)
        return resolve_exit_code(result.status)
