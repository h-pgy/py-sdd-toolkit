import ast
from pathlib import Path
from typing import Any, ClassVar

import pytest
from pydantic import ValidationError

import py_sdd_toolkit.app as app_pkg
import py_sdd_toolkit.app.state as state_pkg
import py_sdd_toolkit.app.state.models as state_models_pkg
from py_sdd_toolkit.app.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class _DummySpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_APPROVED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _DummyTaskState(AbstractTaskState):
    name: ClassVar[str] = "TASK_TDD_RED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, task_state=self)


def test_abstract_state_hierarchy_cannot_be_instantiated_directly() -> None:
    assert issubclass(AbstractSpecState, AbstractState)
    assert issubclass(AbstractTaskState, AbstractState)
    assert AbstractState.is_neutral is False
    assert AbstractSpecState.is_neutral is False
    assert AbstractTaskState.is_neutral is False

    class _IncompleteSpecState(AbstractSpecState):
        name: ClassVar[str] = "INCOMPLETE"

    abstract_classes: tuple[Any, ...] = (
        AbstractState,
        AbstractSpecState,
        AbstractTaskState,
        _IncompleteSpecState,
    )
    for abstract_cls in abstract_classes:
        with pytest.raises(TypeError):
            abstract_cls()


def test_neutral_state_produces_typed_neutral_snapshot() -> None:
    neutral = NeutralState()
    snapshot = neutral.to_snapshot()

    assert NeutralState.name == "NEUTRAL"
    assert NeutralState.is_neutral is True
    assert isinstance(snapshot, StateSnapshot)
    assert snapshot.state is neutral
    assert snapshot.name == "NEUTRAL"
    assert snapshot.is_neutral is True
    assert snapshot.spec_state is None
    assert snapshot.task_state is None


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


def test_public_facades_export_contracts_and_state_package_respects_layer_isolation() -> None:
    expected_model_exports = {"WorkflowContext", "StateSnapshot"}
    expected_state_exports = {
        "AbstractState",
        "AbstractSpecState",
        "AbstractTaskState",
        "NeutralState",
        "WorkflowContext",
        "StateSnapshot",
    }

    assert set(state_models_pkg.__all__) == expected_model_exports
    assert expected_state_exports.issubset(set(state_pkg.__all__))
    assert expected_state_exports.issubset(set(app_pkg.__all__))

    for symbol_name in expected_model_exports:
        assert hasattr(state_models_pkg, symbol_name)
    for facade in (state_pkg, app_pkg):
        for symbol_name in expected_state_exports:
            assert hasattr(facade, symbol_name)

    assert state_pkg.__file__ is not None
    state_root = Path(state_pkg.__file__).resolve().parent
    forbidden_prefixes = (
        "py_sdd_toolkit.app.results",
        "py_sdd_toolkit.app.registry",
        "py_sdd_toolkit.services",
    )
    for py_file in sorted(state_root.rglob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden_prefixes), (
                        f"{py_file}: import proibido {alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(forbidden_prefixes), (
                    f"{py_file}: import proibido {node.module}"
                )
