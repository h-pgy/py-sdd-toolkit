from typing import Any, ClassVar

import pytest

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import AbstractState, NeutralState
from py_sdd_toolkit.application.state.models import StateSnapshot, WorkflowContext
from py_sdd_toolkit.cli.formatters import build_error_result

_VIOLATION = ErrorViolation(rule="required", target="spec", detail="ausente")
_NEXT_ACTION = NextAction(actor=ActionActor.AGENT, action="gate")


class _BusyState(AbstractState):
    """Estado nao neutro, diferente do padrao do envelope."""

    name: ClassVar[str] = "BUSY"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self)


@pytest.mark.parametrize(
    ("exc", "expected"),
    [
        pytest.param(
            BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message="bloqueado",
                violations=(_VIOLATION,),
                log_path="blocked.log",
                next_action=_NEXT_ACTION,
            ),
            ExecutionResult[Any](
                status=ResultStatus.BLOCKED,
                action="demo",
                error=ExecutionError(
                    code=ErrorCode.GATE_PRECONDITION_FAILED,
                    message="bloqueado",
                    violations=(_VIOLATION,),
                    log_path="blocked.log",
                ),
                next_action=_NEXT_ACTION,
            ),
            id="bloqueio",
        ),
        pytest.param(
            CorruptedStateError(
                message="corrompido", violations=(_VIOLATION,), next_action=_NEXT_ACTION
            ),
            ExecutionResult[Any](
                status=ResultStatus.CORRUPTED,
                action="demo",
                error=ExecutionError(
                    code=ErrorCode.INVARIANT_VIOLATION,
                    message="corrompido",
                    violations=(_VIOLATION,),
                ),
                next_action=_NEXT_ACTION,
            ),
            id="estado_corrompido",
        ),
        pytest.param(
            InternalApplicationError("interno", log_path="internal.log"),
            ExecutionResult[Any](
                status=ResultStatus.ERROR,
                action="demo",
                error=ExecutionError(
                    code=ErrorCode.INTERNAL_ERROR, message="interno", log_path="internal.log"
                ),
            ),
            id="erro_interno",
        ),
    ],
)
def test_application_error_keeps_its_own_fields(
    exc: ApplicationError, expected: ExecutionResult[Any]
) -> None:
    result = build_error_result("demo", exc)

    assert result.model_dump() == expected.model_dump()


def test_application_error_context_state_and_warnings_are_used() -> None:
    context = WorkflowContext(branch="00_epico")
    state = _BusyState().to_snapshot()
    warnings = (WarningItem(code="ROLLBACK_FAILED", message="nao desfez"),)
    exc = BlockedActionError(code=ErrorCode.INVALID_ARGUMENT, message="invalido")
    exc.context = context
    exc.state = state
    exc.warnings = warnings

    result = build_error_result("demo", exc)

    assert (result.context, result.state, result.warnings) == (context, state, warnings)


def test_empty_application_error_fields_fall_back_to_envelope_defaults() -> None:
    exc = BlockedActionError(code=ErrorCode.INVALID_ARGUMENT, message="invalido")

    result = build_error_result("demo", exc)

    assert (result.context, result.state, result.warnings) == (
        WorkflowContext(),
        NeutralState().to_snapshot(),
        (),
    )


def test_unexpected_exception_becomes_internal_error() -> None:
    result = build_error_result("demo", RuntimeError("falha inesperada"))

    expected = ExecutionResult[Any](
        status=ResultStatus.ERROR,
        action="demo",
        error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message="falha inesperada"),
    )
    assert result.model_dump() == expected.model_dump()
