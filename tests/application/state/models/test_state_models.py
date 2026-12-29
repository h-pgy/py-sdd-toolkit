from typing import Any, ClassVar

import pytest
from pydantic import ValidationError

import py_sdd_toolkit.application.state.models as state_models_pkg
from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


class _DummySpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_APPROVED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _DummyTaskState(AbstractTaskState):
    name: ClassVar[str] = "TASK_TDD_RED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, task_state=self)


def test_state_snapshot_accepts_typed_states_and_rejects_raw_strings_or_mismatched_types() -> None:
    spec_state = _DummySpecState()
    task_state = _DummyTaskState()
    snapshot = StateSnapshot(
        state=task_state,
        spec_state=spec_state,
        task_state=task_state,
    )

    assert snapshot.state is task_state
    assert snapshot.spec_state is spec_state
    assert snapshot.task_state is task_state
    assert snapshot.name == "TASK_TDD_RED"
    assert snapshot.is_neutral is False

    invalid_payloads: tuple[dict[str, Any], ...] = (
        {"state": "NEUTRAL"},
        {"state": task_state, "spec_state": "SPEC_APPROVED"},
        {"state": task_state, "task_state": "TASK_TDD_RED"},
        {"state": task_state, "spec_state": task_state},
        {"state": task_state, "task_state": spec_state},
    )
    for payload in invalid_payloads:
        with pytest.raises(ValidationError):
            StateSnapshot.model_validate(payload)


def test_state_snapshot_enforces_neutral_invariant() -> None:
    neutral = NeutralState()
    spec_state = _DummySpecState()
    task_state = _DummyTaskState()

    with pytest.raises(ValidationError):
        StateSnapshot(state=neutral, spec_state=spec_state)

    with pytest.raises(ValidationError):
        StateSnapshot(state=neutral, task_state=task_state)

    with pytest.raises(ValidationError):
        StateSnapshot(state=neutral, spec_state=spec_state, task_state=task_state)


def test_workflow_context_defaults_partial_values_and_dto_immutability() -> None:
    empty_ctx = WorkflowContext()
    assert empty_ctx.branch is None
    assert empty_ctx.epic is None
    assert empty_ctx.spec_dir is None
    assert empty_ctx.task_dir is None

    partial_ctx = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")
    assert partial_ctx.branch == "proj_bootstrap"
    assert partial_ctx.epic == "proj_bootstrap"
    assert partial_ctx.spec_dir is None
    assert partial_ctx.task_dir is None

    full_ctx = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
        task_dir="specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado",
    )
    assert full_ctx.spec_dir == "specs/proj_bootstrap/01_contratos_cli"
    assert (
        full_ctx.task_dir
        == "specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado"
    )

    mutable_ctx: Any = full_ctx
    with pytest.raises(ValidationError):
        mutable_ctx.branch = "outra_branch"

    mutable_snapshot: Any = NeutralState().to_snapshot()
    with pytest.raises(ValidationError):
        mutable_snapshot.spec_state = _DummySpecState()


def test_models_serialize_deterministically_to_canonical_json() -> None:
    neutral_snapshot = NeutralState().to_snapshot()
    assert neutral_snapshot.model_dump(mode="json") == {
        "name": "NEUTRAL",
        "is_neutral": True,
        "spec_state": None,
        "task_state": None,
    }

    spec_state = _DummySpecState()
    task_state = _DummyTaskState()
    active_snapshot = StateSnapshot(
        state=task_state,
        spec_state=spec_state,
        task_state=task_state,
    )
    assert active_snapshot.model_dump(mode="json") == {
        "name": "TASK_TDD_RED",
        "is_neutral": False,
        "spec_state": "SPEC_APPROVED",
        "task_state": "TASK_TDD_RED",
    }

    assert WorkflowContext().model_dump(mode="json") == {
        "branch": None,
        "epic": None,
        "spec_dir": None,
        "task_dir": None,
    }
    populated_ctx = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
    )
    assert populated_ctx.model_dump(mode="json") == {
        "branch": "proj_bootstrap",
        "epic": "proj_bootstrap",
        "spec_dir": "specs/proj_bootstrap/01_contratos_cli",
        "task_dir": None,
    }


def test_state_models_public_facade_exports_contracts() -> None:
    expected_model_exports = {"WorkflowContext", "StateSnapshot"}

    assert set(state_models_pkg.__all__) == expected_model_exports
    for symbol_name in expected_model_exports:
        assert hasattr(state_models_pkg, symbol_name)
