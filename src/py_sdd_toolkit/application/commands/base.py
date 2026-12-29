# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_07_comandos_atomicos/TASK.md
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.application.commands.exceptions import IrreversibleCommandError

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseCommand(ABC, Generic[TInput, TOutput]):
    """Contrato abstrato raiz para comandos atomicos."""

    @abstractmethod
    def execute(self, input_dto: TInput) -> TOutput:
        """Executa a operacao atomica do comando."""

    @abstractmethod
    def undo(self) -> None:
        """Reverte os efeitos da execucao do comando."""


class ReversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explicita para comandos atomicos com reversao real em undo()."""


class IrreversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explicita para comandos atomicos sem suporte a rollback."""

    def undo(self) -> None:
        raise IrreversibleCommandError(type(self).__name__)
