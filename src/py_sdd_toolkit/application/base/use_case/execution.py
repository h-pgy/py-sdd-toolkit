# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
"""O que pertence a uma única execução de um BaseUseCase."""

import logging
from typing import Any, TypeVar

from py_sdd_toolkit.application.commands.base import BaseCommand
from py_sdd_toolkit.application.commands.exceptions import IrreversibleCommandError
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")

logger = logging.getLogger(__name__)


class UseCaseExecution:
    """Contexto, estado, avisos e comandos concluídos; nasce e morre em cada run()."""

    def __init__(self, *, state: StateSnapshot) -> None:
        # Vazio até _resolve_context() responder; é o que o erro leva se ela falhar.
        self.context = WorkflowContext()
        self.state = state
        self._warnings: list[WarningItem] = []
        self._executed: list[BaseCommand[Any, Any]] = []

    @property
    def warnings(self) -> tuple[WarningItem, ...]:
        return tuple(self._warnings)

    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut:
        output = command.execute(cmd_input)
        self._executed.append(command)
        return output

    def add_warning(self, warning: WarningItem) -> None:
        self._warnings.append(warning)

    def record_state(self, state: StateSnapshot) -> None:
        self.state = state

    def rollback(self) -> None:
        while self._executed:
            self._undo(self._executed.pop())

    def _undo(self, command: BaseCommand[Any, Any]) -> None:
        name = type(command).__name__
        try:
            command.undo()
        except IrreversibleCommandError as exc:
            logger.warning("Comando irreversível não foi desfeito: %s", name)
            self.add_warning(
                WarningItem(code="ROLLBACK_IRREVERSIBLE", message=exc.message, target=name)
            )
        except Exception as exc:
            logger.exception("Falha ao desfazer %s", name)
            self.add_warning(WarningItem(code="ROLLBACK_FAILED", message=str(exc), target=name))
