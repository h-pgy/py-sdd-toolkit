"""Tratador de exceções inesperadas na borda CLI."""

import traceback

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.cli.formatters import (
    HumanResultFormatter,
    JsonResultFormatter,
    ResultFormatterProtocol,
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


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliBootstrapErrorHandler(CliBootstrapErrorHandlerProtocol):
    """Traduz exceções inesperadas de bootstrap ou despacho em erro padronizado."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        return self._handle(exc, mode=mode, as_json=as_json, io=io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def _handle(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        traceback.print_exception(exc, file=io.stderr)
        result = ExecutionResultFactory.failed(
            action="bootstrap",
            error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
        )
        if as_json or mode == CliMode.AGENT:
            self._stdout_writer(JsonResultFormatter(mode=mode)(result), io=io)
        else:
            self._stderr_writer(self._human_formatter(result), io=io)
        return resolve_exit_code(result.status)
