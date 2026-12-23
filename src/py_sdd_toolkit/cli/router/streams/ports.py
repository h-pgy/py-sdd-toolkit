"""Protocolos de streams e estratégias de entrada/saída do roteador CLI."""

from __future__ import annotations

from abc import abstractmethod
from typing import TYPE_CHECKING, Protocol, TypeVar

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.models import CliIO

TRawInput_contra = TypeVar("TRawInput_contra", contravariant=True)
TResolvedInput_co = TypeVar("TResolvedInput_co", covariant=True)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class StdinPort(Protocol):
    """Contrato mínimo de leitura de entrada padrão."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def read(self, size: int = -1) -> str: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def isatty(self) -> bool: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class OutputStreamPort(Protocol):
    """Contrato mínimo de escrita em stream de saída."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def write(self, data: str) -> int: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class StdinResolverProtocol(Protocol[TRawInput_contra, TResolvedInput_co]):
    """Estratégia callable para resolver entrada combinando argumento e stdin."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def __call__(self, raw_input: TRawInput_contra, stdin: StdinPort) -> TResolvedInput_co: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class StreamWriterProtocol(Protocol):
    """Estratégia callable para emitir texto formatado em CliIO."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @abstractmethod
    def __call__(self, payload: str, *, io: CliIO) -> None: ...
