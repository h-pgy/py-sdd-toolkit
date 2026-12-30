# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
"""O que pertence a uma única execução de um BaseUseCase."""

from typing import TypeVar

from py_sdd_toolkit.application.commands.base import BaseCommand
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


class UseCaseExecution:
    """Contexto, estado, avisos e comandos concluídos; nasce e morre em cada run()."""

    def __init__(self, *, state: StateSnapshot) -> None:
        # Vazio até _resolve_context() responder; é o que o erro leva se ela falhar.
        self.context = WorkflowContext()
        self.state = state

    @property
    def warnings(self) -> tuple[WarningItem, ...]:
        raise NotImplementedError

    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut:
        raise NotImplementedError

    def add_warning(self, warning: WarningItem) -> None:
        raise NotImplementedError

    def record_state(self, state: StateSnapshot) -> None:
        raise NotImplementedError

    def rollback(self) -> None:
        raise NotImplementedError
