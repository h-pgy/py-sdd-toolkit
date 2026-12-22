from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.app.commands.exceptions import IrreversibleCommandError

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/07_comandos_atomicos/TASK.md
class BaseCommand(ABC, Generic[TInput, TOutput]):
    """Contrato abstrato raiz para comandos atomicos."""

    @abstractmethod
    def execute(self, input_dto: TInput) -> TOutput:
        """Executa a operacao atomica do comando."""

    @abstractmethod
    def undo(self) -> None:
        """Reverte os efeitos da execucao do comando."""


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/07_comandos_atomicos/TASK.md
class ReversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explicita para comandos atomicos com reversao real em undo()."""


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/07_comandos_atomicos/TASK.md
class IrreversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explicita para comandos atomicos sem suporte a rollback."""

    def undo(self) -> None:
        raise IrreversibleCommandError(type(self).__name__)
