import ast
import inspect
from pathlib import Path
from typing import ClassVar, get_type_hints

import pytest

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.state as state_pkg
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.application.state.protocols import StateValidatorPort


class _DummySpecState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_APPROVED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _DummyTaskState(AbstractTaskState):
    name: ClassVar[str] = "TASK_TDD_RED"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, task_state=self)


class _InMemoryStateValidator:
    """Double estrutural de StateValidatorPort sem heranca explicita."""

    def __init__(
        self,
        current_state: AbstractState,
        *,
        corrupted: bool = False,
    ) -> None:
        self._current_state = current_state
        self._corrupted = corrupted

    def validate_invariants(self, context: WorkflowContext) -> AbstractState:
        if self._corrupted:
            raise CorruptedStateError(
                code=ErrorCode.INVARIANT_VIOLATION,
                message=f"Estado corrompido na branch {context.branch!r}.",
                violations=(
                    ErrorViolation(
                        rule="SPEC_FRONTMATTER_VALID",
                        target=context.spec_dir or "specs/",
                        detail="Frontmatter obrigatorio ausente ou invalido.",
                    ),
                ),
            )
        return self._current_state

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState:
        current_state = self.validate_invariants(context)
        if not isinstance(current_state, required_states):
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message=(
                    f"Estado atual {current_state.name!r} nao satisfaz "
                    f"os estados requeridos."
                ),
            )
        return current_state


def _as_validator(validator: StateValidatorPort) -> StateValidatorPort:
    assert getattr(StateValidatorPort, "_is_protocol", False) is True
    assert hasattr(StateValidatorPort, "validate_invariants")
    assert hasattr(StateValidatorPort, "assert_preconditions")
    return validator


def test_state_validator_port_structural_contract_and_signatures() -> None:
    assert getattr(StateValidatorPort, "_is_protocol", False) is True

    invariants_sig = inspect.signature(StateValidatorPort.validate_invariants)
    assert tuple(invariants_sig.parameters) == ("self", "context")
    invariants_hints = get_type_hints(StateValidatorPort.validate_invariants)
    assert invariants_hints["context"] is WorkflowContext
    assert invariants_hints["return"] is AbstractState

    preconditions_sig = inspect.signature(StateValidatorPort.assert_preconditions)
    assert tuple(preconditions_sig.parameters) == (
        "self",
        "context",
        "required_states",
    )
    preconditions_hints = get_type_hints(StateValidatorPort.assert_preconditions)
    assert preconditions_hints["context"] is WorkflowContext
    assert preconditions_hints["required_states"] == tuple[type[AbstractState], ...]
    assert preconditions_hints["return"] is AbstractState

    validator = _as_validator(_InMemoryStateValidator(NeutralState()))
    ctx = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")
    assert isinstance(validator.validate_invariants(ctx), NeutralState)
    assert isinstance(
        validator.assert_preconditions(ctx, (NeutralState,)),
        NeutralState,
    )


def test_validate_invariants_phase_one_returns_typed_state_with_snapshot() -> None:
    ctx = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
    )
    cases: tuple[tuple[AbstractState, str, bool], ...] = (
        (NeutralState(), "NEUTRAL", True),
        (_DummySpecState(), "SPEC_APPROVED", False),
        (_DummyTaskState(), "TASK_TDD_RED", False),
    )

    for expected_state, expected_name, expected_neutral in cases:
        validator = _as_validator(_InMemoryStateValidator(expected_state))
        resolved = validator.validate_invariants(ctx)
        assert resolved is expected_state

        snapshot = resolved.to_snapshot()
        assert isinstance(snapshot, StateSnapshot)
        assert snapshot.name == expected_name
        assert snapshot.is_neutral is expected_neutral


def test_validate_invariants_phase_one_raises_corrupted_state_error() -> None:
    ctx = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
    )
    validator = _as_validator(
        _InMemoryStateValidator(_DummySpecState(), corrupted=True)
    )

    with pytest.raises(CorruptedStateError) as exc_info:
        validator.validate_invariants(ctx)

    err = exc_info.value
    assert err.code == ErrorCode.INVARIANT_VIOLATION
    assert err.status == ResultStatus.CORRUPTED
    assert len(err.violations) == 1
    assert err.violations[0].rule == "SPEC_FRONTMATTER_VALID"


def test_assert_preconditions_phase_two_allows_required_states_and_blocks_disallowed() -> None:
    ctx = WorkflowContext(
        branch="proj_bootstrap",
        epic="proj_bootstrap",
        spec_dir="specs/proj_bootstrap/01_contratos_cli",
        task_dir="specs/proj_bootstrap/01_contratos_cli/tasks/04_estados_abstratos_e_validador",
    )

    neutral = NeutralState()
    spec_state = _DummySpecState()
    task_state = _DummyTaskState()

    assert (
        _as_validator(_InMemoryStateValidator(neutral)).assert_preconditions(
            ctx,
            (NeutralState,),
        )
        is neutral
    )
    assert (
        _as_validator(_InMemoryStateValidator(spec_state)).assert_preconditions(
            ctx,
            (AbstractSpecState,),
        )
        is spec_state
    )
    assert (
        _as_validator(_InMemoryStateValidator(task_state)).assert_preconditions(
            ctx,
            (AbstractTaskState, NeutralState),
        )
        is task_state
    )

    blocked_validator = _as_validator(_InMemoryStateValidator(spec_state))
    with pytest.raises(BlockedActionError) as exc_info:
        blocked_validator.assert_preconditions(ctx, (AbstractTaskState,))

    err = exc_info.value
    assert err.code == ErrorCode.GATE_PRECONDITION_FAILED
    assert err.status == ResultStatus.BLOCKED


def test_state_validator_port_reexported_in_facades_and_isolated_from_domain() -> None:
    assert "StateValidatorPort" in state_pkg.__all__
    assert getattr(state_pkg, "StateValidatorPort", None) is StateValidatorPort

    assert "StateValidatorPort" in app_pkg.__all__
    assert getattr(app_pkg, "StateValidatorPort", None) is StateValidatorPort

    assert state_pkg.__file__ is not None
    ports_file = Path(state_pkg.__file__).resolve().parent / "protocols.py"
    tree = ast.parse(ports_file.read_text(encoding="utf-8"), filename=str(ports_file))
    forbidden_prefixes = (
        "py_sdd_toolkit.services",
        "py_sdd_toolkit.application.results",
        "py_sdd_toolkit.application.registry",
    )
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert not alias.name.startswith(forbidden_prefixes), (
                    f"{ports_file}: import proibido {alias.name}"
                )
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert not node.module.startswith(forbidden_prefixes), (
                f"{ports_file}: import proibido {node.module}"
            )
