import logging

import pytest

from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.commands.base import BaseCommand, IrreversibleCommand
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.base import NeutralState


class _RecordingReversibleCommand(BaseCommand[str, str]):
    def __init__(
        self,
        name: str,
        events: list[str],
        *,
        execute_error: Exception | None = None,
        undo_error: Exception | None = None,
    ) -> None:
        self._name = name
        self._events = events
        self._execute_error = execute_error
        self._undo_error = undo_error

    def execute(self, input_dto: str) -> str:
        self._events.append(f"execute:{self._name}:{input_dto}")
        if self._execute_error is not None:
            raise self._execute_error
        return f"done:{self._name}:{input_dto}"

    def undo(self) -> None:
        self._events.append(f"undo:{self._name}")
        if self._undo_error is not None:
            raise self._undo_error


class _RecordingIrreversibleCommand(IrreversibleCommand[str, str]):
    def __init__(self, name: str, events: list[str]) -> None:
        self._name = name
        self._events = events

    def execute(self, input_dto: str) -> str:
        self._events.append(f"execute:{self._name}:{input_dto}")
        return f"irreversible:{self._name}:{input_dto}"


@pytest.fixture
def execution() -> UseCaseExecution:
    return UseCaseExecution(state=NeutralState().to_snapshot())


def test_rollback_undoes_completed_commands_in_lifo_order_idempotently(
    execution: UseCaseExecution,
) -> None:
    events: list[str] = []
    failure = BlockedActionError(code=ErrorCode.CHECK_FAILED, message="Falha durante cmd3.")

    outputs = [
        execution.run_command(_RecordingReversibleCommand("cmd1", events), "one"),
        execution.run_command(_RecordingReversibleCommand("cmd2", events), "two"),
    ]
    with pytest.raises(BlockedActionError) as exc_info:
        execution.run_command(
            _RecordingReversibleCommand("cmd3", events, execute_error=failure), "three"
        )
    execution.rollback()
    execution.rollback()

    assert outputs == ["done:cmd1:one", "done:cmd2:two"]
    assert exc_info.value is failure
    assert execution.warnings == ()
    assert events == [
        "execute:cmd1:one",
        "execute:cmd2:two",
        "execute:cmd3:three",
        "undo:cmd2",
        "undo:cmd1",
    ]


def test_rollback_records_warning_for_irreversible_command_and_continues_unwinding(
    execution: UseCaseExecution, caplog: pytest.LogCaptureFixture
) -> None:
    events: list[str] = []
    execution.run_command(_RecordingReversibleCommand("cmd1", events), "a")
    execution.run_command(_RecordingIrreversibleCommand("cmd2", events), "b")

    execution.rollback()

    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd1"]
    assert len(execution.warnings) == 1
    assert execution.warnings[0].code == "ROLLBACK_IRREVERSIBLE"
    assert execution.warnings[0].target == "_RecordingIrreversibleCommand"
    assert [record.levelno for record in caplog.records] == [logging.WARNING]


def test_rollback_records_warning_for_undo_exception_and_continues_unwinding(
    execution: UseCaseExecution, caplog: pytest.LogCaptureFixture
) -> None:
    events: list[str] = []
    undo_error = RuntimeError("erro no undo")
    execution.run_command(_RecordingReversibleCommand("cmd1", events), "a")
    execution.run_command(_RecordingReversibleCommand("cmd2", events, undo_error=undo_error), "b")

    execution.rollback()

    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd2", "undo:cmd1"]
    assert execution.warnings == (
        WarningItem(
            code="ROLLBACK_FAILED",
            message="erro no undo",
            target="_RecordingReversibleCommand",
        ),
    )
    assert [record.levelno for record in caplog.records] == [logging.ERROR]
    assert caplog.records[0].exc_info is not None
    assert caplog.records[0].exc_info[1] is undo_error


def test_warnings_keep_order_of_use_case_and_rollback(execution: UseCaseExecution) -> None:
    added = WarningItem(
        code="FILE_KEPT", message="Arquivo existente mantido.", target="README.md"
    )
    execution.add_warning(added)
    execution.run_command(_RecordingIrreversibleCommand("cmd1", []), "a")

    execution.rollback()

    assert execution.warnings[0] == added
    assert [warning.code for warning in execution.warnings] == [
        "FILE_KEPT",
        "ROLLBACK_IRREVERSIBLE",
    ]
