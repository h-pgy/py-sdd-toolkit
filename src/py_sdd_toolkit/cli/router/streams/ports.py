# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Protocolos de streams e estratégias de entrada/saída do roteador CLI."""

from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.models import CliIO


class StdinPort(Protocol):
    """Contrato mínimo de leitura de entrada padrão."""

    @abstractmethod
    def read(self, size: int = -1) -> str: ...

    @abstractmethod
    def isatty(self) -> bool: ...


class OutputStreamPort(Protocol):
    """Contrato mínimo de escrita em stream de saída."""

    @abstractmethod
    def write(self, data: str) -> int: ...


class StreamWriterProtocol(Protocol):
    """Estratégia callable para emitir texto formatado em CliIO."""

    @abstractmethod
    def __call__(self, payload: str, *, io: CliIO) -> None: ...
