"""Protocolos centrais de emissão e despacho do roteador CLI."""

from abc import abstractmethod
from collections.abc import Sequence
from typing import Any, Protocol

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliResultEmitterProtocol(Protocol):
    """Contrato estrutural para emissão de resultados e erros na CLI."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def emit_error(self, action: str, exc: ApplicationError, *, io: CliIO) -> int: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliModeDispatcherProtocol(Protocol):
    """Contrato estrutural de dispatcher para um modo da CLI."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int: ...
