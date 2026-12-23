"""Tratador de excecoes inesperadas na borda CLI."""

from py_sdd_toolkit.cli.formatters import ResultFormatterProtocol
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliIO, StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliBootstrapErrorHandler:
    """Stub minimo do tratador de erro de bootstrap da CLI."""

    def __init__(
        self,
        *,
        stdout_writer: StreamWriterProtocol | None = None,
        stderr_writer: StreamWriterProtocol | None = None,
        human_formatter: ResultFormatterProtocol | None = None,
    ) -> None:
        raise NotImplementedError

    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        raise NotImplementedError
