# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Protocolos de streams e estratégias de entrada/saída do roteador CLI."""

from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Protocol, TypeVar

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.models import CliIO

TRawInput_contra = TypeVar("TRawInput_contra", contravariant=True)
TResolvedInput_co = TypeVar("TResolvedInput_co", covariant=True)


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


class StdinResolverProtocol(Protocol[TRawInput_contra, TResolvedInput_co]):
    """Estratégia callable para resolver entrada combinando argumento e stdin."""

    @abstractmethod
    def __call__(self, raw_input: TRawInput_contra, stdin: StdinPort) -> TResolvedInput_co: ...


class StreamWriterProtocol(Protocol):
    """Estratégia callable para emitir texto formatado em CliIO."""

    @abstractmethod
    def __call__(self, payload: str, *, io: CliIO) -> None: ...
