"""Colaborador callable para execução de BaseCommand com pilha LIFO e rollback."""

from typing import Any, TypeVar

from py_sdd_toolkit.app.base.use_case.lifo_stack import LifoStack
from py_sdd_toolkit.app.base.use_case.ports import LoggerPort
from py_sdd_toolkit.app.commands.base import BaseCommand
from py_sdd_toolkit.app.commands.exceptions import IrreversibleCommandError
from py_sdd_toolkit.app.results.models.warning import WarningItem

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class CommandExecutor:
    """Executa comandos atômicos mantendo pilha LIFO fixa para rollback idempotente."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(
        self,
        *,
        logger: LoggerPort,
        stack: LifoStack[BaseCommand[Any, Any]] | None = None,
    ) -> None:
        self._logger = logger
        self.__executed_commands = self._build_stack(stack)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @staticmethod
    def _build_stack(
        stack: LifoStack[BaseCommand[Any, Any]] | None,
    ) -> LifoStack[BaseCommand[Any, Any]]:
        if stack is not None:
            return stack
        return LifoStack()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        output = command.execute(cmd_input)
        self.__executed_commands.push(command)
        return output

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def rollback(self) -> tuple[WarningItem, ...]:
        warnings: list[WarningItem] = []
        while (command := self.__executed_commands.pop()) is not None:
            warning = self._undo_command(command)
            if warning is not None:
                warnings.append(warning)
        return tuple(warnings)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _undo_command(self, command: BaseCommand[Any, Any]) -> WarningItem | None:
        try:
            command.undo()
        except IrreversibleCommandError as exc:
            return self._handle_irreversible_command(command, exc)
        except Exception as exc:
            return self._handle_rollback_failure(command, exc)
        return None

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _handle_irreversible_command(
        self,
        command: BaseCommand[Any, Any],
        exc: IrreversibleCommandError,
    ) -> WarningItem:
        command_name = type(command).__name__
        self._logger.warning("Rollback ignorado para comando irreversível: %s", command_name)
        return WarningItem(
            code="ROLLBACK_IRREVERSIBLE",
            message=exc.message,
            target=command_name,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def _handle_rollback_failure(
        self,
        command: BaseCommand[Any, Any],
        exc: Exception,
    ) -> WarningItem:
        command_name = type(command).__name__
        self._logger.exception("Falha no rollback de %s", command_name)
        return WarningItem(
            code="ROLLBACK_FAILED",
            message=str(exc),
            target=command_name,
        )
