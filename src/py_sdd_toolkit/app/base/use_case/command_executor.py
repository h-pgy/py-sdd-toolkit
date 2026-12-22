"""Colaborador callable para execucao de BaseCommand com pilha LIFO e rollback."""

from typing import TypeVar

from py_sdd_toolkit.app.base.use_case.ports import LoggerPort
from py_sdd_toolkit.app.commands.base import BaseCommand
from py_sdd_toolkit.app.results.models.warning import WarningItem

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class CommandExecutor:
    """Executa comandos atomicos mantendo pilha LIFO fixa para rollback idempotente."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(self, *, logger: LoggerPort) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def rollback(self) -> tuple[WarningItem, ...]:
        raise NotImplementedError
