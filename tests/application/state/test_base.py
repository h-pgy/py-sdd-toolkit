import ast
from pathlib import Path
from typing import Any, ClassVar

import pytest

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.state as state_pkg
from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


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


def test_state_public_facades_and_layer_isolation() -> None:
    expected_state_exports = {
        "AbstractState",
        "AbstractSpecState",
        "AbstractTaskState",
        "NeutralState",
        "WorkflowContext",
        "StateSnapshot",
    }

    assert expected_state_exports.issubset(set(state_pkg.__all__))
    assert expected_state_exports.issubset(set(app_pkg.__all__))

    for facade in (state_pkg, app_pkg):
        for symbol_name in expected_state_exports:
            assert hasattr(facade, symbol_name)

    assert state_pkg.__file__ is not None
    state_root = Path(state_pkg.__file__).resolve().parent
    forbidden_prefixes = (
        "py_sdd_toolkit.application.results",
        "py_sdd_toolkit.application.registry",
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
