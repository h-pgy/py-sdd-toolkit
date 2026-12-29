# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
"""Protocolos estruturais do subpacote cli/runner."""

from abc import abstractmethod
from collections.abc import Sequence
from typing import Protocol

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO


class CliRunnerProtocol(Protocol):
    """Contrato de execução de uma invocação completa da CLI."""

    @abstractmethod
    def __call__(self, argv: Sequence[str] | None = None) -> int: ...


class CliBootstrapErrorHandlerProtocol(Protocol):
    """Contrato de tratamento de exceções inesperadas na borda CLI."""

    @abstractmethod
    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int: ...
