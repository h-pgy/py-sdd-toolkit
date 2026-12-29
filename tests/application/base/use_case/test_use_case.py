import logging
import sys
from typing import Any, ClassVar

import pytest

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.base as base_pkg
import py_sdd_toolkit.application.base.use_case as use_case_pkg
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.command_executor import CommandExecutor
from py_sdd_toolkit.application.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.application.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.ports import (
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.application.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.application.commands.base import IrreversibleCommand, ReversibleCommand
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation
from py_sdd_toolkit.application.registry.skills.exceptions import SkillNotFoundError
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


class _FakeLogger:
    def __init__(self) -> None:
        self.warnings: list[tuple[object, tuple[object, ...]]] = []
        self.exceptions: list[tuple[object, tuple[object, ...]]] = []

    def warning(self, msg: object, *args: object) -> None:
        self.warnings.append((msg, args))

    def exception(self, msg: object, *args: object) -> None:
        self.exceptions.append((msg, args))


class _FakeActionRegistry:
    def __init__(self, registered_actions: set[str]) -> None:
        self._registered_actions = registered_actions
        self.validated: list[NextAction] = []

    def validate_next_action(self, next_action: NextAction) -> None:
        self.validated.append(next_action)
        if not next_action.is_external and next_action.action not in self._registered_actions:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Ação não registrada: '{next_action.action}'.",
            )


class _CustomInitialState(AbstractState):
    name: ClassVar[str] = "CUSTOM_INITIAL"
    is_neutral: ClassVar[bool] = False

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self)


class _SpecReadyState(AbstractSpecState):
    name: ClassVar[str] = "SPEC_READY"

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(state=self, spec_state=self)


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
        invariants_error: Exception | None = None,
        preconditions_error: Exception | None = None,
        evaluated_state: AbstractState | None = None,
        invariants_state: AbstractState | None = None,
        preconditions_state: AbstractState | None = None,
    ) -> None:
        self._invariants_error = invariants_error
        self._preconditions_error = preconditions_error
        self._invariants_state = invariants_state or evaluated_state or _SpecReadyState()
        self._preconditions_state = preconditions_state or self._invariants_state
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


class _RecordingReversibleCommand(ReversibleCommand[str, str]):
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


def test_base_use_case_enforces_abstract_contract() -> None:
    class _UseCaseMissingAction(BaseUseCase[str, str]):
        def _execute(self, input_dto: str) -> str:
            return input_dto

    class _UseCaseMissingExecute(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "sample"

    for abstract_cls in (
        BaseUseCase,
        _UseCaseMissingAction,
        _UseCaseMissingExecute,
    ):
        cls_ref: Any = abstract_cls
        with pytest.raises(TypeError):
            cls_ref()


def test_use_case_call_delegates_to_run() -> None:
    class _EchoUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "echo"

        def _execute(self, input_dto: str) -> str:
            return f"echo:{input_dto}"

    logger = _FakeLogger()
    via_call = _EchoUseCase(logger=logger)("hello")
    via_run = _EchoUseCase(logger=logger).run("hello")

    assert via_call == via_run
    assert via_call.status is ResultStatus.OK
    assert via_call.action == "echo"
    assert via_call.data == "echo:hello"


def test_use_case_neutral_state_executes_without_validator_and_resolves_context() -> None:
    expected_context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    class _NeutralUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "neutral_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return expected_context

        def _execute(self, input_dto: str) -> str:
            return f"ok:{input_dto}"

    logger = _FakeLogger()
    default_result = _NeutralUseCase(logger=logger).run("payload-1")

    assert default_result.status is ResultStatus.OK
    assert default_result.is_ok is True
    assert default_result.error is None
    assert default_result.next_action is None
    assert default_result.data == "ok:payload-1"
    assert default_result.context == expected_context
    assert default_result.state == NeutralState().to_snapshot()
    assert default_result.state.is_neutral is True

    custom_state = _CustomInitialState()
    custom_result = _NeutralUseCase(logger=logger, initial_state=custom_state).run("payload-2")

    assert custom_result.status is ResultStatus.OK
    assert custom_result.context == expected_context
    assert custom_result.state == custom_state.to_snapshot()
    assert custom_result.state.name == "CUSTOM_INITIAL"


def test_use_case_non_neutral_state_fails_when_state_validator_is_missing() -> None:
    executed = False

    class _ProtectedUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecReadyState,)

        @property
        def action(self) -> str:
            return "protected_action"

        def _execute(self, input_dto: str) -> str:
            nonlocal executed
            executed = True
            return input_dto

    logger = _FakeLogger()
    result = _ProtectedUseCase(logger=logger, state_validator=None).run("payload")

    assert executed is False
    assert result.status is ResultStatus.ERROR
    assert result.error is not None
    assert result.error.code is ErrorCode.INTERNAL_ERROR
    assert "protected_action" in result.error.message


def test_use_case_two_phase_state_validation_enforces_corrupted_before_blocked_and_uses_evaluated_snapshot() -> None:  # noqa: E501
    executed_inputs: list[str] = []

    class _SpecUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecReadyState,)

        @property
        def action(self) -> str:
            return "spec_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return WorkflowContext(branch="proj_bootstrap")

        def _execute(self, input_dto: str) -> str:
            executed_inputs.append(input_dto)
            return f"ran:{input_dto}"

    logger = _FakeLogger()

    corrupted_validator = _FakeStateValidator(
        invariants_error=CorruptedStateError(message="Frontmatter inconsistente.")
    )
    corrupted_result = _SpecUseCase(
        logger=logger, state_validator=corrupted_validator
    ).run("case-corrupted")

    assert corrupted_result.status is ResultStatus.CORRUPTED
    assert corrupted_result.error is not None
    assert corrupted_result.error.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted_validator.calls == ["invariants:proj_bootstrap"]
    assert executed_inputs == []

    blocked_validator = _FakeStateValidator(
        preconditions_error=BlockedActionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Estado atual não permitido.",
        )
    )
    blocked_result = _SpecUseCase(
        logger=logger, state_validator=blocked_validator
    ).run("case-blocked")

    assert blocked_result.status is ResultStatus.BLOCKED
    assert blocked_result.error is not None
    assert blocked_result.error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked_validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_SpecReadyState",
    ]
    assert executed_inputs == []

    evaluated_state = _SpecReadyState()
    ok_validator = _FakeStateValidator(evaluated_state=evaluated_state)
    ok_result = _SpecUseCase(logger=logger, state_validator=ok_validator).run("case-ok")

    assert ok_result.status is ResultStatus.OK
    assert ok_result.data == "ran:case-ok"
    assert ok_result.state == evaluated_state.to_snapshot()
    assert ok_validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_SpecReadyState",
    ]
    assert executed_inputs == ["case-ok"]


def test_command_executor_and_use_case_rollback_reversible_commands_in_lifo_order_idempotently(
) -> None:
    events: list[str] = []
    outputs: list[str] = []

    class _LifoUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "lifo_rollback"

        def _execute(self, input_dto: str) -> str:
            outputs.append(
                self._run_command(_RecordingReversibleCommand("cmd1", events), "one")
            )
            outputs.append(
                self._run_command(_RecordingReversibleCommand("cmd2", events), "two")
            )
            self._run_command(
                _RecordingReversibleCommand(
                    "cmd3",
                    events,
                    execute_error=BlockedActionError(
                        code=ErrorCode.CHECK_FAILED,
                        message="Falha durante cmd3.",
                    ),
                ),
                "three",
            )
            return input_dto

    logger = _FakeLogger()
    use_case = _LifoUseCase(logger=logger)
    result = use_case.run("start")
    use_case.rollback()

    assert outputs == ["done:cmd1:one", "done:cmd2:two"]
    assert result.status is ResultStatus.BLOCKED
    assert result.error is not None
    assert result.error.code is ErrorCode.CHECK_FAILED
    assert result.warnings == ()
    assert events == [
        "execute:cmd1:one",
        "execute:cmd2:two",
        "execute:cmd3:three",
        "undo:cmd2",
        "undo:cmd1",
    ]


def test_rollback_records_warning_for_irreversible_command_and_continues_unwinding() -> None:
    events: list[str] = []

    class _MixedCommandsUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "mixed_rollback"

        def _execute(self, input_dto: str) -> str:
            self._run_command(_RecordingReversibleCommand("cmd1", events), "a")
            self._run_command(_RecordingIrreversibleCommand("cmd2", events), "b")
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message="Erro original após comando irreversível.",
            )

    logger = _FakeLogger()
    result = _MixedCommandsUseCase(logger=logger).run("go")

    assert result.status is ResultStatus.BLOCKED
    assert result.error is not None
    assert result.error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd1"]
    assert len(result.warnings) == 1
    assert result.warnings[0].code == "ROLLBACK_IRREVERSIBLE"
    assert result.warnings[0].target == "_RecordingIrreversibleCommand"
    assert len(logger.warnings) == 1
    assert logger.exceptions == []


def test_rollback_records_warning_for_undo_exception_and_continues_unwinding() -> None:
    events: list[str] = []

    class _BrokenUndoUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "broken_undo_rollback"

        def _execute(self, input_dto: str) -> str:
            self._run_command(_RecordingReversibleCommand("cmd1", events), "a")
            self._run_command(
                _RecordingReversibleCommand(
                    "cmd2",
                    events,
                    undo_error=RuntimeError("erro no undo"),
                ),
                "b",
            )
            raise BlockedActionError(
                code=ErrorCode.TESTS_FAILED,
                message="Suíte falhou.",
            )

    logger = _FakeLogger()
    result = _BrokenUndoUseCase(logger=logger).run("go")

    assert result.status is ResultStatus.BLOCKED
    assert result.error is not None
    assert result.error.code is ErrorCode.TESTS_FAILED
    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd2", "undo:cmd1"]
    assert len(result.warnings) == 1
    assert result.warnings[0] == WarningItem(
        code="ROLLBACK_FAILED",
        message="erro no undo",
        target="_RecordingReversibleCommand",
    )
    assert len(logger.exceptions) == 1


def test_use_case_translates_application_errors_preserving_status_metadata_and_warnings() -> None:
    events: list[str] = []
    violation = ErrorViolation(rule="R01", target="TASK.md", detail="Campo inválido")
    suggested = NextAction(actor=ActionActor.HUMAN, action="git status", is_external=True)
    ctx = WorkflowContext(branch="proj_bootstrap", spec_dir="specs/proj_bootstrap/01")

    class _BlockedUseCase(BaseUseCase[None, None]):
        @property
        def action(self) -> str:
            return "blocked_case"

        def _resolve_context(self, input_dto: None) -> WorkflowContext:
            return ctx

        def _execute(self, input_dto: None) -> None:
            self._run_command(_RecordingIrreversibleCommand("audit", events), "x")
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message="Bloqueado no gate.",
                violations=(violation,),
                log_path="/tmp/gate.log",
                next_action=suggested,
            )

    class _CorruptedUseCase(BaseUseCase[None, None]):
        @property
        def action(self) -> str:
            return "corrupted_case"

        def _execute(self, input_dto: None) -> None:
            raise CorruptedStateError(
                message="Estado corrompido.",
                violations=(violation,),
            )

    class _InternalUseCase(BaseUseCase[None, None]):
        @property
        def action(self) -> str:
            return "internal_case"

        def _execute(self, input_dto: None) -> None:
            raise InternalApplicationError("Erro interno controlado.", log_path="/tmp/internal.log")

    logger = _FakeLogger()

    blocked_result = _BlockedUseCase(logger=logger).run(None)
    assert blocked_result.status is ResultStatus.BLOCKED
    assert blocked_result.data is None
    assert blocked_result.error is not None
    assert blocked_result.error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked_result.error.message == "Bloqueado no gate."
    assert blocked_result.error.violations == (violation,)
    assert blocked_result.error.log_path == "/tmp/gate.log"
    assert blocked_result.next_action == suggested
    assert blocked_result.context == ctx
    assert blocked_result.state == NeutralState().to_snapshot()
    assert len(blocked_result.warnings) == 1
    assert blocked_result.warnings[0].code == "ROLLBACK_IRREVERSIBLE"

    corrupted_result = _CorruptedUseCase(logger=logger).run(None)
    assert corrupted_result.status is ResultStatus.CORRUPTED
    assert corrupted_result.data is None
    assert corrupted_result.error is not None
    assert corrupted_result.error.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted_result.error.violations == (violation,)

    internal_result = _InternalUseCase(logger=logger).run(None)
    assert internal_result.status is ResultStatus.ERROR
    assert internal_result.data is None
    assert internal_result.error is not None
    assert internal_result.error.code is ErrorCode.INTERNAL_ERROR
    assert internal_result.error.log_path == "/tmp/internal.log"

    assert logger.exceptions == []


def test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging() -> (
    None
):
    events: list[str] = []
    ctx = WorkflowContext(branch="proj_bootstrap", task_dir="tasks/08")

    class _CrashingUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "crashing_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return ctx

        def _execute(self, input_dto: str) -> str:
            self._run_command(_RecordingReversibleCommand("cmd1", events), "a")
            self._run_command(_RecordingIrreversibleCommand("cmd2", events), "b")
            raise RuntimeError("falha inesperada")

    logger = _FakeLogger()
    result = _CrashingUseCase(logger=logger).run("boom")

    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd1"]
    assert result.status is ResultStatus.ERROR
    assert result.data is None
    assert result.error is not None
    assert result.error.code is ErrorCode.INTERNAL_ERROR
    assert result.error.message == "falha inesperada"
    assert result.context == ctx
    assert len(result.warnings) == 1
    assert result.warnings[0].code == "ROLLBACK_IRREVERSIBLE"
    assert len(logger.exceptions) == 1


def test_use_case_logger_factory_configures_stderr_null_propagate_and_avoids_duplicate_handlers(
) -> None:
    logger_name = "py_sdd_toolkit.tests.isolated_logger_factory"

    class _DefaultStderrUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "stderr_case"

        def _execute(self, input_dto: str) -> str:
            return input_dto

    class _NullLoggerUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "null_case"

        def _execute(self, input_dto: str) -> str:
            return input_dto

    stderr_uc_logger_name = (
        f"{_DefaultStderrUseCase.__module__}.{_DefaultStderrUseCase.__qualname__}"
    )
    null_uc_logger_name = f"{_NullLoggerUseCase.__module__}.{_NullLoggerUseCase.__qualname__}"

    try:
        stderr_logger = UseCaseLoggerFactory.create(logger_name)
        stderr_logger = UseCaseLoggerFactory.create(logger_name, logger_type=LoggerType.STDERR)
        logger_port: LoggerPort = stderr_logger
        assert logger_port is stderr_logger
        assert len(stderr_logger.handlers) == 1
        assert isinstance(stderr_logger.handlers[0], logging.StreamHandler)
        assert stderr_logger.handlers[0].stream is sys.stderr
        assert stderr_logger.handlers[0].formatter is not None
        assert stderr_logger.propagate is True

        null_logger = UseCaseLoggerFactory.create(logger_name, logger_type=LoggerType.NULL)
        assert len(null_logger.handlers) == 1
        assert isinstance(null_logger.handlers[0], logging.NullHandler)
        assert null_logger.propagate is False

        prop_logger = UseCaseLoggerFactory.create(logger_name, logger_type=LoggerType.PROPAGATE)
        assert prop_logger.handlers == []
        assert prop_logger.propagate is True

        _DefaultStderrUseCase()
        uc_stderr_logger = logging.getLogger(stderr_uc_logger_name)
        assert len(uc_stderr_logger.handlers) == 1
        assert isinstance(uc_stderr_logger.handlers[0], logging.StreamHandler)
        assert uc_stderr_logger.handlers[0].stream is sys.stderr

        _NullLoggerUseCase(logger_type=LoggerType.NULL)
        uc_null_logger = logging.getLogger(null_uc_logger_name)
        assert len(uc_null_logger.handlers) == 1
        assert isinstance(uc_null_logger.handlers[0], logging.NullHandler)
        assert uc_null_logger.propagate is False
    finally:
        for name in (logger_name, stderr_uc_logger_name, null_uc_logger_name):
            logging.getLogger(name).handlers.clear()


def test_use_case_logger_factory_rejects_unsupported_logger_type() -> None:
    invalid_type: Any = "stdout"

    with pytest.raises(InternalApplicationError) as exc_info:
        UseCaseLoggerFactory.create("py_sdd_toolkit.tests.invalid_logger", logger_type=invalid_type)

    assert exc_info.value.code is ErrorCode.INTERNAL_ERROR
    assert "stdout" in exc_info.value.message


def test_next_action_validator_accepts_none_unconfigured_registries_and_valid_next_action() -> None:
    skill = SkillDescriptor(name="sdd-implementation", description="Etapa 5 Green Phase")
    skill_registry = SkillRegistry()
    skill_registry.register(skill)
    skill_validator_port: SkillValidatorPort = skill_registry
    action_registry = _FakeActionRegistry({"implement"})

    unconfigured = NextActionValidator()
    assert unconfigured(None) is None

    no_skill_action = NextAction(actor=ActionActor.AGENT, action="implement")
    assert unconfigured(no_skill_action) == no_skill_action

    configured = NextActionValidator(
        action_registry=action_registry,
        skill_registry=skill_validator_port,
    )
    assert configured(no_skill_action) == no_skill_action

    full_next_action = NextAction(actor=ActionActor.AGENT, action="implement", skill=skill)

    class _NextActionUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "plan_next"

        def _execute(self, input_dto: str) -> str:
            return input_dto

        def _build_next_action(self, output: str) -> NextAction | None:
            return full_next_action

    logger = _FakeLogger()
    result = _NextActionUseCase(
        logger=logger,
        action_registry=action_registry,
        skill_registry=skill_registry,
    ).run("ok")

    assert result.status is ResultStatus.OK
    assert result.next_action == full_next_action
    assert action_registry.validated[-1] == full_next_action


def test_next_action_validation_failure_on_success_triggers_rollback_and_returns_blocked() -> None:
    registered_skill = SkillDescriptor(name="sdd-review", description="Etapa 6 Revisão")
    missing_skill = SkillDescriptor(name="sdd-inexistente", description="Skill ausente")
    skill_registry = SkillRegistry()
    skill_registry.register(registered_skill)
    action_registry = _FakeActionRegistry({"review"})

    events_skill: list[str] = []

    class _BadSkillNextActionUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "bad_skill_next"

        def _execute(self, input_dto: str) -> str:
            self._run_command(_RecordingReversibleCommand("step1", events_skill), input_dto)
            return input_dto

        def _build_next_action(self, output: str) -> NextAction | None:
            return NextAction(actor=ActionActor.AGENT, action="review", skill=missing_skill)

    logger = _FakeLogger()
    skill_result = _BadSkillNextActionUseCase(
        logger=logger,
        action_registry=action_registry,
        skill_registry=skill_registry,
    ).run("run-1")

    assert events_skill == ["execute:step1:run-1", "undo:step1"]
    assert skill_result.status is ResultStatus.BLOCKED
    assert skill_result.error is not None
    assert skill_result.error.code is ErrorCode.INVALID_ARGUMENT

    events_action: list[str] = []

    class _BadActionNextActionUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "bad_action_next"

        def _execute(self, input_dto: str) -> str:
            self._run_command(_RecordingReversibleCommand("step1", events_action), input_dto)
            return input_dto

        def _build_next_action(self, output: str) -> NextAction | None:
            return NextAction(
                actor=ActionActor.AGENT,
                action="unregistered_action",
                skill=registered_skill,
            )

    action_result = _BadActionNextActionUseCase(
        logger=logger,
        action_registry=action_registry,
        skill_registry=skill_registry,
    ).run("run-2")

    assert events_action == ["execute:step1:run-2", "undo:step1"]
    assert action_result.status is ResultStatus.BLOCKED
    assert action_result.error is not None
    assert action_result.error.code is ErrorCode.INVALID_ARGUMENT


def test_next_action_validation_runs_on_application_error_next_action() -> None:
    registered_skill = SkillDescriptor(name="sdd-tdd", description="Etapa 4 TDD")
    missing_skill = SkillDescriptor(name="sdd-desconhecida", description="Ausente")
    skill_registry = SkillRegistry()
    skill_registry.register(registered_skill)
    action_registry = _FakeActionRegistry({"tdd"})

    valid_next = NextAction(actor=ActionActor.AGENT, action="tdd", skill=registered_skill)
    invalid_next = NextAction(actor=ActionActor.AGENT, action="tdd", skill=missing_skill)

    class _ErrorWithNextActionUseCase(BaseUseCase[NextAction, None]):
        @property
        def action(self) -> str:
            return "error_with_next"

        def _execute(self, input_dto: NextAction) -> None:
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message="Pré-condição ausente.",
                next_action=input_dto,
            )

    logger = _FakeLogger()
    ok_error_result = _ErrorWithNextActionUseCase(
        logger=logger,
        action_registry=action_registry,
        skill_registry=skill_registry,
    ).run(valid_next)

    assert ok_error_result.status is ResultStatus.BLOCKED
    assert ok_error_result.next_action == valid_next
    assert action_registry.validated == [valid_next]

    with pytest.raises(SkillNotFoundError):
        _ErrorWithNextActionUseCase(
            logger=logger,
            action_registry=action_registry,
            skill_registry=skill_registry,
        ).run(invalid_next)


def test_use_case_public_facades_export_all_contracts_and_preserve_app_exports() -> None:
    expected_use_case_exports: dict[str, object] = {
        "BaseUseCase": BaseUseCase,
        "CommandExecutor": CommandExecutor,
        "LoggerPort": LoggerPort,
        "LoggerType": LoggerType,
        "NextActionValidator": NextActionValidator,
        "NextActionValidatorPort": NextActionValidatorPort,
        "SkillValidatorPort": SkillValidatorPort,
        "StatePreconditionValidator": StatePreconditionValidator,
        "UseCaseErrorHandler": UseCaseErrorHandler,
        "UseCaseLoggerFactory": UseCaseLoggerFactory,
    }

    assert set(use_case_pkg.__all__) == set(expected_use_case_exports.keys())
    for symbol_name, expected_obj in expected_use_case_exports.items():
        assert getattr(use_case_pkg, symbol_name, None) is expected_obj

    assert set(expected_use_case_exports.keys()).issubset(set(base_pkg.__all__))
    for symbol_name, expected_obj in expected_use_case_exports.items():
        assert getattr(base_pkg, symbol_name, None) is expected_obj

    expected_app_reexports: dict[str, object] = {
        "BaseUseCase": BaseUseCase,
        "LoggerPort": LoggerPort,
        "NextActionValidatorPort": NextActionValidatorPort,
        "SkillValidatorPort": SkillValidatorPort,
    }
    assert set(expected_app_reexports.keys()).issubset(set(app_pkg.__all__))
    for symbol_name, expected_obj in expected_app_reexports.items():
        assert getattr(app_pkg, symbol_name, None) is expected_obj

    assert {
        "BaseCommand",
        "ExecutionResult",
        "ExecutionResultFactory",
        "IrreversibleCommand",
        "IrreversibleCommandError",
        "NeutralState",
        "ReversibleCommand",
        "SkillRegistry",
    }.issubset(set(app_pkg.__all__))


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
