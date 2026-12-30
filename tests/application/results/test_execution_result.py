from typing import Any

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.results as results_pkg
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.base import NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


def _assert_neutral_snapshot(snapshot: StateSnapshot) -> None:
    assert isinstance(snapshot.state, NeutralState)
    assert snapshot.name == "NEUTRAL"
    assert snapshot.is_neutral is True
    assert snapshot.spec_state is None
    assert snapshot.task_state is None
    assert snapshot == NeutralState().to_snapshot()


class _SamplePayload(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: str


def test_execution_result_model_defaults_and_immutability() -> None:
    minimal = ExecutionResult[None](status=ResultStatus.OK, action="init")
    assert minimal.status is ResultStatus.OK
    assert minimal.action == "init"
    assert minimal.data is None
    assert minimal.error is None
    assert minimal.warnings == ()
    assert minimal.next_action is None
    assert minimal.context == WorkflowContext()
    _assert_neutral_snapshot(minimal.state)

    payload = _SamplePayload(value="created")
    warning = WarningItem(code="MINOR", message="Aviso nao bloqueante.")
    next_action = NextAction(actor=ActionActor.AGENT, action="tdd")
    context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")
    state = NeutralState().to_snapshot()

    full = ExecutionResult[_SamplePayload](
        status=ResultStatus.OK,
        action="init",
        data=payload,
        warnings=(warning,),
        next_action=next_action,
        context=context,
        state=state,
    )
    assert full.data == payload
    assert full.warnings == (warning,)
    assert full.next_action == next_action
    assert full.context == context
    assert full.state == state

    mutable_result: Any = full
    with pytest.raises(ValidationError):
        mutable_result.action = "other"

    assert "schema_version" not in ExecutionResult.model_fields
    assert "exit_code" not in ExecutionResult.model_fields
    assert not hasattr(minimal, "schema_version")
    assert not hasattr(minimal, "exit_code")


def test_execution_result_enforces_status_error_invariant() -> None:
    error = ExecutionError(
        code=ErrorCode.INVALID_ARGUMENT,
        message="Argumento invalido.",
    )

    with pytest.raises(ValidationError):
        ExecutionResult(status=ResultStatus.OK, action="init", error=error)

    for failure_status in (
        ResultStatus.BLOCKED,
        ResultStatus.CORRUPTED,
        ResultStatus.ERROR,
    ):
        with pytest.raises(ValidationError):
            ExecutionResult(status=failure_status, action="gate", error=None)


def test_execution_result_tells_success_and_warnings() -> None:
    warning = WarningItem(code="STALE_REF", message="Referencia antiga.")

    ok_clean = ExecutionResult[None](status=ResultStatus.OK, action="status")
    assert ok_clean.is_ok is True
    assert ok_clean.has_warnings is False

    ok_warn = ExecutionResult[None](
        status=ResultStatus.OK, action="status", warnings=(warning,)
    )
    assert ok_warn.is_ok is True
    assert ok_warn.has_warnings is True

    blocked = ExecutionResult[None](
        status=ResultStatus.BLOCKED,
        action="gate",
        error=ExecutionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Gate bloqueado.",
        ),
        warnings=(warning,),
    )
    assert blocked.is_ok is False
    assert blocked.has_warnings is True


def test_public_facades_export_execution_result_with_json_dump() -> None:
    assert {"ActionActor", "NextAction", "ResultStatus", "WarningItem"}.issubset(
        set(results_pkg.__all__)
    )
    for facade in (results_pkg, app_pkg):
        assert "ExecutionResult" in facade.__all__
        assert getattr(facade, "ExecutionResult", None) is ExecutionResult

    payload = _SamplePayload(value="serialized")
    warning = WarningItem(code="W1", message="Aviso.")
    next_action = NextAction(actor=ActionActor.AGENT, action="implement", params={"task": "06"})
    context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    result = ExecutionResult[_SamplePayload](
        status=ResultStatus.OK,
        action="tdd",
        data=payload,
        warnings=(warning,),
        next_action=next_action,
        context=context,
    )
    dumped = result.model_dump(mode="json")

    assert set(dumped.keys()) == {
        "status",
        "action",
        "data",
        "error",
        "warnings",
        "next_action",
        "context",
        "state",
    }
    assert "schema_version" not in dumped
    assert "exit_code" not in dumped
    assert dumped == {
        "status": "ok",
        "action": "tdd",
        "data": {"value": "serialized"},
        "error": None,
        "warnings": [{"code": "W1", "message": "Aviso.", "target": None}],
        "next_action": {
            "actor": "agent",
            "action": "implement",
            "params": {"task": "06"},
            "skill": None,
            "is_external": False,
        },
        "context": {
            "branch": "proj_bootstrap",
            "epic": "proj_bootstrap",
            "spec_dir": None,
            "task_dir": None,
        },
        "state": {
            "name": "NEUTRAL",
            "is_neutral": True,
            "spec_state": None,
            "task_state": None,
        },
    }
