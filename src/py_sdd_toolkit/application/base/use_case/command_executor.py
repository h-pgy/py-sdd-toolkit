# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
"""Colaborador callable para execução de BaseCommand com pilha LIFO e rollback."""

from typing import Any, TypeVar

from py_sdd_toolkit.application.base.use_case.lifo_stack import LifoStack
from py_sdd_toolkit.application.base.use_case.ports import LoggerPort
from py_sdd_toolkit.application.commands.base import BaseCommand
from py_sdd_toolkit.application.commands.exceptions import IrreversibleCommandError
from py_sdd_toolkit.application.results.models.warning import WarningItem

TCmdIn = TypeVar("TCmdIn")
TCmdOut = TypeVar("TCmdOut")


class CommandExecutor:
    """Executa comandos atômicos mantendo pilha LIFO fixa para rollback idempotente."""

    def __init__(
        self,
        *,
        logger: LoggerPort,
        stack: LifoStack[BaseCommand[Any, Any]] | None = None,
    ) -> None:
        self._logger = logger
        self.__executed_commands = self._build_stack(stack)

    @staticmethod
    def _build_stack(
        stack: LifoStack[BaseCommand[Any, Any]] | None,
    ) -> LifoStack[BaseCommand[Any, Any]]:
        if stack is not None:
            return stack
        return LifoStack()

    def __call__(
        self,
        command: BaseCommand[TCmdIn, TCmdOut],
        cmd_input: TCmdIn,
    ) -> TCmdOut:
        output = command.execute(cmd_input)
        self.__executed_commands.push(command)
        return output

    def rollback(self) -> tuple[WarningItem, ...]:
        warnings: list[WarningItem] = []
        while (command := self.__executed_commands.pop()) is not None:
            warning = self._undo_command(command)
            if warning is not None:
                warnings.append(warning)
        return tuple(warnings)

    def _undo_command(self, command: BaseCommand[Any, Any]) -> WarningItem | None:
        try:
            command.undo()
        except IrreversibleCommandError as exc:
            return self._handle_irreversible_command(command, exc)
        except Exception as exc:
            return self._handle_rollback_failure(command, exc)
        return None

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
