from typing import Any

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.results as results_pkg
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.protocol import ResultProtocol
from py_sdd_toolkit.application.results.status import ResultStatus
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


def _consume_protocol(result: ResultProtocol[_SamplePayload]) -> tuple[Any, ...]:
    return (
        result.status,
        result.action,
        result.data,
        result.error,
        result.warnings,
        result.next_action,
        result.context,
        result.state,
        result.is_ok,
        result.has_errors,
        result.has_warnings,
    )


def test_execution_result_model_defaults_immutability_and_separation_from_factory() -> None:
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
    for factory_method in ("ok", "blocked", "corrupted", "failed"):
        assert not hasattr(ExecutionResult, factory_method)


def test_execution_result_factory_builds_ok_and_failure_results_with_defaults() -> None:
    ok_minimal = ExecutionResultFactory.ok(action="init")
    assert isinstance(ok_minimal, ExecutionResult)
    assert ok_minimal.status is ResultStatus.OK
    assert ok_minimal.action == "init"
    assert ok_minimal.data is None
    assert ok_minimal.error is None
    assert ok_minimal.warnings == ()
    assert ok_minimal.next_action is None
    assert ok_minimal.context == WorkflowContext()
    _assert_neutral_snapshot(ok_minimal.state)

    payload = _SamplePayload(value="ok")
    warning = WarningItem(code="WARN_1", message="Atencao.")
    next_action = NextAction(actor=ActionActor.HUMAN, action="git status", is_external=True)
    context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")
    state = NeutralState().to_snapshot()

    ok_full = ExecutionResultFactory.ok(
        action="init",
        data=payload,
        warnings=(warning,),
        next_action=next_action,
        context=context,
        state=state,
    )
    assert ok_full.status is ResultStatus.OK
    assert ok_full.data == payload
    assert ok_full.warnings == (warning,)
    assert ok_full.next_action == next_action
    assert ok_full.context == context
    assert ok_full.state == state

    blocked_error = ExecutionError(
        code=ErrorCode.GATE_PRECONDITION_FAILED,
        message="Pre-condicao nao atendida.",
    )
    blocked = ExecutionResultFactory.blocked(action="gate", error=blocked_error)
    assert isinstance(blocked, ExecutionResult)
    assert blocked.status is ResultStatus.BLOCKED
    assert blocked.data is None
    assert blocked.error == blocked_error
    assert blocked.context == WorkflowContext()
    _assert_neutral_snapshot(blocked.state)

    corrupted_error = ExecutionError(
        code=ErrorCode.INVARIANT_VIOLATION,
        message="Estado corrompido.",
    )
    corrupted = ExecutionResultFactory.corrupted(
        action="gate",
        error=corrupted_error,
        warnings=(warning,),
        context=context,
        state=state,
    )
    assert corrupted.status is ResultStatus.CORRUPTED
    assert corrupted.data is None
    assert corrupted.error == corrupted_error
    assert corrupted.warnings == (warning,)
    assert corrupted.context == context
    assert corrupted.state == state

    internal_error = ExecutionError(
        code=ErrorCode.INTERNAL_ERROR,
        message="Falha inesperada.",
    )
    failed = ExecutionResultFactory.failed(
        action="gate",
        error=internal_error,
        next_action=next_action,
    )
    assert failed.status is ResultStatus.ERROR
    assert failed.data is None
    assert failed.error == internal_error
    assert failed.next_action == next_action
    _assert_neutral_snapshot(failed.state)

    mutable_failed: Any = failed
    with pytest.raises(ValidationError):
        mutable_failed.action = "changed"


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


def test_execution_result_inspection_helpers_with_and_without_errors_and_warnings() -> None:
    warning = WarningItem(code="STALE_REF", message="Referencia antiga.")

    ok_clean = ExecutionResultFactory.ok(action="status")
    assert ok_clean.is_ok is True
    assert ok_clean.has_errors is False
    assert ok_clean.has_warnings is False
    assert ok_clean.has_error_code(ErrorCode.INVALID_ARGUMENT) is False
    assert ok_clean.violation_rules() == ()

    ok_warn = ExecutionResultFactory.ok(action="status", warnings=(warning,))
    assert ok_warn.is_ok is True
    assert ok_warn.has_errors is False
    assert ok_warn.has_warnings is True
    assert ok_warn.violation_rules() == ()

    blocked_error = ExecutionError(
        code=ErrorCode.GATE_PRECONDITION_FAILED,
        message="Gate bloqueado.",
        violations=(
            ErrorViolation(rule="branch_check", target="git", detail="Branch incorreta."),
            ErrorViolation(rule="hash_check", target="TESTS.md", detail="Hash divergente."),
        ),
    )
    blocked = ExecutionResultFactory.blocked(
        action="gate",
        error=blocked_error,
        warnings=(warning,),
    )
    assert blocked.is_ok is False
    assert blocked.has_errors is True
    assert blocked.has_warnings is True
    assert blocked.has_error_code(ErrorCode.GATE_PRECONDITION_FAILED) is True
    assert blocked.has_error_code(ErrorCode.INTERNAL_ERROR) is False
    assert blocked.violation_rules() == ("branch_check", "hash_check")


def test_result_protocol_defines_read_only_cli_agnostic_interface_and_structural_conformance() -> (
    None
):
    expected_properties = (
        "status",
        "action",
        "data",
        "error",
        "warnings",
        "next_action",
        "context",
        "state",
        "is_ok",
        "has_errors",
        "has_warnings",
    )

    for prop_name in expected_properties:
        descriptor = getattr(ResultProtocol, prop_name, None)
        assert isinstance(descriptor, property), f"{prop_name} deve ser property em ResultProtocol."
        assert descriptor.fset is None, f"{prop_name} deve ser somente leitura em ResultProtocol."

    assert not hasattr(ResultProtocol, "schema_version")
    assert not hasattr(ResultProtocol, "exit_code")

    payload = _SamplePayload(value="protocol-ok")
    result = ExecutionResultFactory.ok(action="init", data=payload)
    consumed = _consume_protocol(result)
    assert consumed == (
        ResultStatus.OK,
        "init",
        payload,
        None,
        (),
        None,
        WorkflowContext(),
        result.state,
        True,
        False,
        False,
    )
    _assert_neutral_snapshot(consumed[7])


def test_public_facades_export_result_protocol_execution_result_and_factory_with_json_dump() -> (
    None
):
    expected_exports = {"ExecutionResult", "ExecutionResultFactory", "ResultProtocol"}

    assert expected_exports.issubset(set(results_pkg.__all__))
    assert {"ActionActor", "NextAction", "ResultStatus", "WarningItem"}.issubset(
        set(results_pkg.__all__)
    )
    assert expected_exports.issubset(set(app_pkg.__all__))

    for facade in (results_pkg, app_pkg):
        for symbol_name in expected_exports:
            assert hasattr(facade, symbol_name)

    payload = _SamplePayload(value="serialized")
    warning = WarningItem(code="W1", message="Aviso.")
    next_action = NextAction(actor=ActionActor.AGENT, action="implement", params={"task": "06"})
    context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    result = ExecutionResultFactory.ok(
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
