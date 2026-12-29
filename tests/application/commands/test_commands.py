from typing import Any

import pytest

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.commands as commands_pkg
from py_sdd_toolkit.application.commands.base import (
    BaseCommand,
    IrreversibleCommand,
    ReversibleCommand,
)
from py_sdd_toolkit.application.commands.exceptions import IrreversibleCommandError
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.results.status import ResultStatus


def test_base_command_and_reversible_command_enforce_abstract_execute_and_undo() -> None:
    class _BaseOnlyExecute(BaseCommand[str, str]):
        def execute(self, input_dto: str) -> str:
            return input_dto

    class _BaseOnlyUndo(BaseCommand[str, str]):
        def undo(self) -> None:
            return None

    class _ReversibleOnlyExecute(ReversibleCommand[str, str]):
        def execute(self, input_dto: str) -> str:
            return input_dto

    class _ReversibleOnlyUndo(ReversibleCommand[str, str]):
        def undo(self) -> None:
            return None

    assert issubclass(ReversibleCommand, BaseCommand)

    for abstract_cls in (
        BaseCommand,
        ReversibleCommand,
        _BaseOnlyExecute,
        _BaseOnlyUndo,
        _ReversibleOnlyExecute,
        _ReversibleOnlyUndo,
    ):
        cls_ref: Any = abstract_cls
        with pytest.raises(TypeError):
            cls_ref()


def test_reversible_command_executes_typed_io_and_reverts_state_on_undo() -> None:
    class _AppendItemCommand(ReversibleCommand[str, int]):
        def __init__(self, target: list[str]) -> None:
            self._target = target
            self._appended = False

        def execute(self, input_dto: str) -> int:
            self._target.append(input_dto)
            self._appended = True
            return len(self._target)

        def undo(self) -> None:
            if self._appended:
                self._target.pop()
                self._appended = False

    state = ["initial"]
    command = _AppendItemCommand(state)

    assert isinstance(command, BaseCommand)
    assert isinstance(command, ReversibleCommand)

    new_size = command.execute("added")
    assert new_size == 2
    assert state == ["initial", "added"]

    undo_fn: Any = command.undo
    assert undo_fn() is None
    assert state == ["initial"]


def test_irreversible_command_requires_only_execute_and_raises_on_undo() -> None:
    class _IncompleteIrreversible(IrreversibleCommand[str, str]):
        pass

    class _SendAuditCommand(IrreversibleCommand[str, str]):
        def execute(self, input_dto: str) -> str:
            return f"sent:{input_dto}"

    assert issubclass(IrreversibleCommand, BaseCommand)
    assert not issubclass(IrreversibleCommand, ReversibleCommand)

    for abstract_cls in (IrreversibleCommand, _IncompleteIrreversible):
        cls_ref: Any = abstract_cls
        with pytest.raises(TypeError):
            cls_ref()

    command = _SendAuditCommand()
    assert isinstance(command, BaseCommand)
    assert isinstance(command, IrreversibleCommand)
    assert command.execute("event-1") == "sent:event-1"

    with pytest.raises(IrreversibleCommandError) as exc_info:
        command.undo()

    assert "_SendAuditCommand" in exc_info.value.message
    assert "_SendAuditCommand" in str(exc_info.value)


def test_irreversible_command_error_contract_inherits_internal_application_error() -> None:
    error = IrreversibleCommandError("PublishReleaseCommand")

    assert isinstance(error, InternalApplicationError)
    assert isinstance(error, ApplicationError)
    assert error.status is ResultStatus.ERROR
    assert error.code is ErrorCode.INTERNAL_ERROR
    assert error.violations == ()
    assert error.log_path is None
    assert "PublishReleaseCommand" in error.message
    assert "PublishReleaseCommand" in str(error)


def test_commands_public_facades_export_all_contracts_and_preserve_app_exports() -> None:
    expected_exports: dict[str, object] = {
        "BaseCommand": BaseCommand,
        "ReversibleCommand": ReversibleCommand,
        "IrreversibleCommand": IrreversibleCommand,
        "IrreversibleCommandError": IrreversibleCommandError,
    }

    assert set(commands_pkg.__all__) == set(expected_exports.keys())
    for symbol_name, expected_obj in expected_exports.items():
        assert getattr(commands_pkg, symbol_name, None) is expected_obj

    assert set(expected_exports.keys()).issubset(set(app_pkg.__all__))
    for symbol_name, expected_obj in expected_exports.items():
        assert getattr(app_pkg, symbol_name, None) is expected_obj

    assert {
        "ExecutionResult",
        "ExecutionResultFactory",
        "NeutralState",
        "SkillRegistry",
    }.issubset(set(app_pkg.__all__))
