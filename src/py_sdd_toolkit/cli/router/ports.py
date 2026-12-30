# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Protocolos centrais de emissão e despacho do roteador CLI."""

from abc import abstractmethod
from collections.abc import Sequence
from typing import Any, Protocol

from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


class CliResultEmitterProtocol(Protocol):
    """Contrato estrutural para emissão de resultados e erros na CLI."""

    @abstractmethod
    def emit_result(
        self,
        result: ExecutionResult[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int: ...

    @abstractmethod
    def emit_error(self, action: str, exc: Exception, *, io: CliIO) -> int: ...


class CliModeDispatcherProtocol(Protocol):
    """Contrato estrutural de dispatcher para um modo da CLI."""

    @abstractmethod
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int: ...
