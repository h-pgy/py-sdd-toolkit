# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
"""Tratador de exceções da inicialização da CLI."""

import traceback

from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.cli.formatters import (
    HumanResultFormatter,
    JsonResultFormatter,
    ResultFormatterProtocol,
    build_error_result,
)
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import (
    CliIO,
    StderrWriter,
    StdoutWriter,
    StreamWriterProtocol,
)
from py_sdd_toolkit.cli.runner.ports import CliBootstrapErrorHandlerProtocol
from py_sdd_toolkit.cli.utils import resolve_exit_code


class CliBootstrapErrorHandler(CliBootstrapErrorHandlerProtocol):
    """Responde como `bootstrap` às exceções que chegam ao CliRunner."""

    def __init__(
        self,
        *,
        stdout_writer: StreamWriterProtocol | None = None,
        stderr_writer: StreamWriterProtocol | None = None,
        human_formatter: ResultFormatterProtocol | None = None,
    ) -> None:
        self._stdout_writer = stdout_writer or StdoutWriter()
        self._stderr_writer = stderr_writer or StderrWriter()
        self._human_formatter = human_formatter or HumanResultFormatter()

    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        return self._handle(exc, mode=mode, as_json=as_json, io=io)

    def _handle(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        if not isinstance(exc, ApplicationError):
            traceback.print_exception(exc, file=io.stderr)
        result = build_error_result("bootstrap", exc)
        if as_json or mode == CliMode.AGENT:
            self._stdout_writer(JsonResultFormatter(mode=mode)(result), io=io)
        else:
            self._stderr_writer(self._human_formatter(result), io=io)
        return resolve_exit_code(result.status)
