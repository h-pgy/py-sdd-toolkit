from typing import ClassVar

import pytest

from py_sdd_toolkit.app.base.use_case.base import BaseUseCase
from py_sdd_toolkit.app.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
)
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class _FakeLogger:
    def __init__(self) -> None:
        self.warnings: list[tuple[object, tuple[object, ...]]] = []
        self.exceptions: list[tuple[object, tuple[object, ...]]] = []

    def warning(self, msg: object, *args: object) -> None:
        self.warnings.append((msg, args))

    def exception(self, msg: object, *args: object) -> None:
        self.exceptions.append((msg, args))


class _CustomInitialState(AbstractState):
    name: ClassVar[str] = "CUSTOM_INITIAL"
    is_neutral: ClassVar[bool] = False

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self)


class _SpecInProgressState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_IN_PROGRESS"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


class _TaskReadyState(AbstractTaskState):
    name: ClassVar[str] = "TASK_READY"

    def __init__(self, spec_state: AbstractSpecState) -> None:
        self._spec_state = spec_state

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self._spec_state, task_state=self)


class _FakeStateValidator:
    def __init__(
        self,
        *,
        invariants_state: AbstractState | None = None,
        preconditions_state: AbstractState | None = None,
        invariants_error: Exception | None = None,
        preconditions_error: Exception | None = None,
    ) -> None:
        self._invariants_state = invariants_state or _SpecInProgressState()
        self._preconditions_state = preconditions_state or self._invariants_state
        self._invariants_error = invariants_error
        self._preconditions_error = preconditions_error
        self.calls: list[str] = []

    def validate_invariants(self, context: WorkflowContext) -> AbstractState:
        self.calls.append(f"invariants:{context.branch}")
        if self._invariants_error is not None:
            raise self._invariants_error
        return self._invariants_state

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState:
        names = ",".join(state_cls.__name__ for state_cls in required_states)
        self.calls.append(f"preconditions:{context.branch}:{names}")
        if self._preconditions_error is not None:
            raise self._preconditions_error
        return self._preconditions_state


def test_resolve_context_application_errors_are_translated_to_execution_result() -> None:
    violation = ErrorViolation(
        rule="R_BRANCH",
        target="git",
        detail="Branch não corresponde ao épico.",
    )
    suggested = NextAction(
        actor=ActionActor.HUMAN,
        action="git checkout proj_bootstrap",
        is_external=True,
    )
    executed = False

    class _BlockedContextUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecInProgressState,)

        @property
        def action(self) -> str:
            return "blocked_context_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            raise BlockedActionError(
                code=ErrorCode.BRANCH_MISMATCH,
                message="Branch divergente.",
                violations=(violation,),
                log_path="/tmp/branch.log",
                next_action=suggested,
            )

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    class _CorruptedContextUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecInProgressState,)

        @property
        def action(self) -> str:
            return "corrupted_context_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            raise CorruptedStateError(
                message="Metadados de contexto corrompidos.",
                violations=(violation,),
            )

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    logger = _FakeLogger()
    validator = _FakeStateValidator()

    blocked_result = _BlockedContextUseCase(
        logger=logger,
        state_validator=validator,
    ).run("payload-1")

    assert executed is False
    assert validator.calls == []
    assert logger.exceptions == []
    assert blocked_result.status is ResultStatus.BLOCKED
    assert blocked_result.data is None
    assert blocked_result.error is not None
    assert blocked_result.error.code is ErrorCode.BRANCH_MISMATCH
    assert blocked_result.error.message == "Branch divergente."
    assert blocked_result.error.violations == (violation,)
    assert blocked_result.error.log_path == "/tmp/branch.log"
    assert blocked_result.next_action == suggested
    assert blocked_result.context == WorkflowContext()
    assert blocked_result.state == NeutralState().to_snapshot()

    custom_initial = _CustomInitialState()
    corrupted_result = _CorruptedContextUseCase(
        logger=logger,
        state_validator=validator,
        initial_state=custom_initial,
    ).run("payload-2")

    assert executed is False
    assert validator.calls == []
    assert logger.exceptions == []
    assert corrupted_result.status is ResultStatus.CORRUPTED
    assert corrupted_result.data is None
    assert corrupted_result.error is not None
    assert corrupted_result.error.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted_result.error.message == "Metadados de contexto corrompidos."
    assert corrupted_result.error.violations == (violation,)
    assert corrupted_result.context == WorkflowContext()
    assert corrupted_result.state == custom_initial.to_snapshot()


def test_resolve_context_unexpected_exception_returns_internal_error_with_logging() -> None:
    executed = False
    custom_initial = _CustomInitialState()

    class _CrashingContextUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "crashing_context_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            raise RuntimeError("falha ao resolver branch")

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    logger = _FakeLogger()
    result = _CrashingContextUseCase(
        logger=logger,
        initial_state=custom_initial,
    ).run("payload")

    assert executed is False
    assert len(logger.exceptions) == 1
    assert result.status is ResultStatus.ERROR
    assert result.data is None
    assert result.error is not None
    assert result.error.code is ErrorCode.INTERNAL_ERROR
    assert result.error.message == "falha ao resolver branch"
    assert result.context == WorkflowContext()
    assert result.state == custom_initial.to_snapshot()


def test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot() -> None:
    executed = False
    phase1_state = _SpecInProgressState()
    resolved_context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    class _ProtectedUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_TaskReadyState,)

        @property
        def action(self) -> str:
            return "phase2_blocked_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return resolved_context

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    validator = _FakeStateValidator(
        invariants_state=phase1_state,
        preconditions_error=BlockedActionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Pré-condição da Fase 2 não atendida.",
        ),
    )
    logger = _FakeLogger()

    result = _ProtectedUseCase(logger=logger, state_validator=validator).run("payload")

    assert executed is False
    assert validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_TaskReadyState",
    ]
    assert result.status is ResultStatus.BLOCKED
    assert result.data is None
    assert result.error is not None
    assert result.error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert result.context == resolved_context
    assert result.state == phase1_state.to_snapshot()
    assert result.state.is_neutral is False
    assert result.state.name == "SPEC_IN_PROGRESS"


def test_phase1_corrupted_error_keeps_initial_state_snapshot_and_skips_callback() -> None:
    recorded_snapshots: list[StateSnapshot] = []
    direct_validator = _FakeStateValidator(
        invariants_error=CorruptedStateError(message="Invariante quebrada na Fase 1.")
    )
    precondition_validator = StatePreconditionValidator(
        required_states=(_SpecInProgressState,),
        state_validator=direct_validator,
    )

    with pytest.raises(CorruptedStateError):
        precondition_validator(
            WorkflowContext(branch="proj_bootstrap"),
            action="check_phase1",
            on_state_evaluated=recorded_snapshots.append,
        )

    assert recorded_snapshots == []
    assert direct_validator.calls == ["invariants:proj_bootstrap"]

    executed = False

    class _CorruptedPhase1UseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecInProgressState,)

        @property
        def action(self) -> str:
            return "phase1_corrupted_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return WorkflowContext(branch="proj_bootstrap")

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    logger = _FakeLogger()
    default_result = _CorruptedPhase1UseCase(
        logger=logger,
        state_validator=_FakeStateValidator(
            invariants_error=CorruptedStateError(message="Estado corrompido.")
        ),
    ).run("case-default")

    assert executed is False
    assert default_result.status is ResultStatus.CORRUPTED
    assert default_result.state == NeutralState().to_snapshot()

    custom_initial = _CustomInitialState()
    custom_result = _CorruptedPhase1UseCase(
        logger=logger,
        state_validator=_FakeStateValidator(
            invariants_error=CorruptedStateError(message="Estado corrompido.")
        ),
        initial_state=custom_initial,
    ).run("case-custom")

    assert executed is False
    assert custom_result.status is ResultStatus.CORRUPTED
    assert custom_result.state == custom_initial.to_snapshot()


def test_state_precondition_validator_preserves_backward_compatibility_without_callback() -> None:
    neutral_validator = StatePreconditionValidator(
        required_states=(NeutralState,),
        state_validator=None,
    )
    assert neutral_validator(WorkflowContext(), action="neutral_op") == NeutralState().to_snapshot()

    evaluated = _SpecInProgressState()
    fake_validator = _FakeStateValidator(
        invariants_state=evaluated,
        preconditions_state=evaluated,
    )
    strict_validator = StatePreconditionValidator(
        required_states=(_SpecInProgressState,),
        state_validator=fake_validator,
    )

    snapshot = strict_validator(WorkflowContext(branch="proj_bootstrap"), action="strict_op")

    assert snapshot == evaluated.to_snapshot()
    assert fake_validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_SpecInProgressState",
    ]


def test_phase2_refined_state_overrides_phase1_snapshot_on_success() -> None:
    phase1_state = _SpecInProgressState()
    phase2_state = _TaskReadyState(spec_state=phase1_state)

    recorded_snapshots: list[StateSnapshot] = []
    direct_validator = _FakeStateValidator(
        invariants_state=phase1_state,
        preconditions_state=phase2_state,
    )
    precondition_validator = StatePreconditionValidator(
        required_states=(_TaskReadyState,),
        state_validator=direct_validator,
    )

    final_snapshot = precondition_validator(
        WorkflowContext(branch="proj_bootstrap"),
        action="refined_op",
        on_state_evaluated=recorded_snapshots.append,
    )

    assert recorded_snapshots == [phase1_state.to_snapshot()]
    assert final_snapshot == phase2_state.to_snapshot()

    class _RefinedStateUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_TaskReadyState,)

        @property
        def action(self) -> str:
            return "refined_use_case"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return WorkflowContext(branch="proj_bootstrap")

        def _execute(self, input_dto: str) -> str:
            return f"ok:{input_dto}"

    uc_validator = _FakeStateValidator(
        invariants_state=phase1_state,
        preconditions_state=phase2_state,
    )
    result = _RefinedStateUseCase(
        logger=_FakeLogger(),
        state_validator=uc_validator,
    ).run("payload")

    assert result.status is ResultStatus.OK
    assert result.data == "ok:payload"
    assert result.state == phase2_state.to_snapshot()
    assert result.state.spec_state == phase1_state
    assert result.state.task_state == phase2_state
