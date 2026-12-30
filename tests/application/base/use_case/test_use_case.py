import logging
import sys
from typing import Any, ClassVar, Literal

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.base as base_pkg
import py_sdd_toolkit.application.base.use_case as use_case_pkg
from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.ports import LoggerPort
from py_sdd_toolkit.application.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.application.commands.base import BaseCommand, IrreversibleCommand
from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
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

_USE_CASE_WARNING = WarningItem(
    code="FILE_KEPT", message="Arquivo existente mantido.", target="README.md"
)


class _FakeLogger:
    def __init__(self) -> None:
        self.warnings: list[tuple[object, tuple[object, ...]]] = []
        self.exceptions: list[tuple[object, tuple[object, ...]]] = []

    def warning(self, msg: object, *args: object) -> None:
        self.warnings.append((msg, args))

    def exception(self, msg: object, *args: object) -> None:
        self.exceptions.append((msg, args))


def _make_action_registry(action: str) -> ActionRegistry:
    def _unused_factory(context: SharedContext) -> BaseOrchestrator[Any, Any]:
        raise NotImplementedError

    registry = ActionRegistry()
    registry.register(
        ActionDescriptor(
            action=action,
            description="Ação de teste.",
            input_model=BaseModel,
            orchestrator_factory=_unused_factory,
        )
    )
    return registry


def _make_skill_registry(skill: SkillDescriptor) -> SkillRegistry:
    registry = SkillRegistry()
    registry.register(skill)
    return registry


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


class _RecordingReversibleCommand(BaseCommand[str, str]):
    def __init__(
        self,
        name: str,
        events: list[str],
        *,
        execute_error: BaseException | None = None,
    ) -> None:
        self._name = name
        self._events = events
        self._execute_error = execute_error

    def execute(self, input_dto: str) -> str:
        self._events.append(f"execute:{self._name}:{input_dto}")
        if self._execute_error is not None:
            raise self._execute_error
        return f"done:{self._name}:{input_dto}"

    def undo(self) -> None:
        self._events.append(f"undo:{self._name}")


class _RecordingIrreversibleCommand(IrreversibleCommand[str, str]):
    def __init__(self, name: str, events: list[str]) -> None:
        self._name = name
        self._events = events

    def execute(self, input_dto: str) -> str:
        self._events.append(f"execute:{self._name}:{input_dto}")
        return f"irreversible:{self._name}:{input_dto}"


def test_base_use_case_enforces_abstract_contract() -> None:
    class _UseCaseMissingAction(BaseUseCase[str, str]):
        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: None, execution: UseCaseExecution) -> None:
            execution.run_command(_RecordingIrreversibleCommand("audit", events), "x")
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

        def _execute(self, input_dto: None, execution: UseCaseExecution) -> None:
            raise CorruptedStateError(
                message="Estado corrompido.",
                violations=(violation,),
            )

    class _InternalUseCase(BaseUseCase[None, None]):
        @property
        def action(self) -> str:
            return "internal_case"

        def _execute(self, input_dto: None, execution: UseCaseExecution) -> None:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            execution.run_command(_RecordingReversibleCommand("cmd1", events), "a")
            execution.run_command(_RecordingIrreversibleCommand("cmd2", events), "b")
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            return input_dto

    class _NullLoggerUseCase(BaseUseCase[str, str]):
        @property
        def action(self) -> str:
            return "null_case"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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


class _SuggestingUseCase(BaseUseCase[NextAction, str]):
    """Roda um comando e sugere, no sucesso, a próxima ação recebida na entrada."""

    def __init__(self, events: list[str], *, action_registry: ActionRegistry) -> None:
        super().__init__(logger=_FakeLogger(), action_registry=action_registry)
        self._events = events
        self._suggested: NextAction | None = None

    @property
    def action(self) -> str:
        return "suggesting_action"

    def _execute(self, input_dto: NextAction, execution: UseCaseExecution) -> str:
        self._suggested = input_dto
        return execution.run_command(_RecordingReversibleCommand("cmd1", self._events), "a")

    def _build_next_action(self, output: str) -> NextAction | None:
        return self._suggested


class _FailingWithSuggestionUseCase(BaseUseCase[NextAction, None]):
    """Roda um comando irreversível, se pedido, e falha sugerindo a próxima ação recebida."""

    def __init__(
        self,
        *,
        action_registry: ActionRegistry,
        skill_registry: SkillRegistry,
        run_irreversible: bool = False,
    ) -> None:
        super().__init__(
            logger=_FakeLogger(),
            action_registry=action_registry,
            skill_registry=skill_registry,
        )
        self._run_irreversible = run_irreversible

    @property
    def action(self) -> str:
        return "failing_action"

    def _execute(self, input_dto: NextAction, execution: UseCaseExecution) -> None:
        if self._run_irreversible:
            execution.run_command(_RecordingIrreversibleCommand("cmd1", []), "a")
        raise BlockedActionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Pré-condição ausente.",
            next_action=input_dto,
        )


def test_unregistered_next_action_on_success_keeps_result_and_commands() -> None:
    events: list[str] = []
    use_case = _SuggestingUseCase(events, action_registry=_make_action_registry("review"))

    result = use_case.run(NextAction(actor=ActionActor.AGENT, action="desconhecida"))

    assert result.status is ResultStatus.OK
    assert result.error is None
    assert result.data == "done:cmd1:a"
    assert result.next_action is None
    assert result.warnings == (
        WarningItem(
            code="NEXT_ACTION_UNREGISTERED",
            message="Próxima ação omitida: a ação 'desconhecida' não está registrada.",
            target="desconhecida",
        ),
    )
    assert events == ["execute:cmd1:a"]


def test_next_action_warning_does_not_leak_into_next_run() -> None:
    use_case = _SuggestingUseCase([], action_registry=_make_action_registry("review"))
    registered = NextAction(actor=ActionActor.AGENT, action="review")

    first = use_case.run(NextAction(actor=ActionActor.AGENT, action="desconhecida"))
    second = use_case.run(registered)

    assert [warning.code for warning in first.warnings] == ["NEXT_ACTION_UNREGISTERED"]
    assert second.warnings == ()
    assert second.next_action == registered


def test_unregistered_next_action_on_error_keeps_original_error() -> None:
    registered_skill = SkillDescriptor(name="sdd-tdd", description="Etapa 4 TDD")
    missing_skill = SkillDescriptor(name="sdd-desconhecida", description="Ausente")
    use_case = _FailingWithSuggestionUseCase(
        action_registry=_make_action_registry("tdd"),
        skill_registry=_make_skill_registry(registered_skill),
        run_irreversible=True,
    )

    result = use_case.run(
        NextAction(actor=ActionActor.AGENT, action="tdd", skill=missing_skill)
    )

    assert result.status is ResultStatus.BLOCKED
    assert result.error is not None
    assert result.error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert result.error.message == "Pré-condição ausente."
    assert result.next_action is None
    assert [warning.code for warning in result.warnings] == [
        "ROLLBACK_IRREVERSIBLE",
        "NEXT_ACTION_UNREGISTERED",
    ]
    assert result.warnings[1] == WarningItem(
        code="NEXT_ACTION_UNREGISTERED",
        message="Próxima ação omitida: a skill 'sdd-desconhecida' não está registrada.",
        target="sdd-desconhecida",
    )


def test_registered_next_action_on_error_is_kept() -> None:
    skill = SkillDescriptor(name="sdd-tdd", description="Etapa 4 TDD")
    registered = NextAction(actor=ActionActor.AGENT, action="tdd", skill=skill)
    use_case = _FailingWithSuggestionUseCase(
        action_registry=_make_action_registry("tdd"),
        skill_registry=_make_skill_registry(skill),
    )

    result = use_case.run(registered)

    assert result.status is ResultStatus.BLOCKED
    assert result.next_action == registered
    assert result.warnings == ()


class _RepeatedUseCase(BaseUseCase[str, str]):
    """Roda um comando com o nome recebido e falha quando a entrada é `failing_input`."""

    def __init__(self, events: list[str], *, failing_input: str) -> None:
        super().__init__(logger=_FakeLogger())
        self._events = events
        self._failing_input = failing_input

    @property
    def action(self) -> str:
        return "repeated_action"

    def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
        output = execution.run_command(_RecordingReversibleCommand(input_dto, self._events), "a")
        if input_dto == self._failing_input:
            raise BlockedActionError(code=ErrorCode.CHECK_FAILED, message="Falha após o comando.")
        return output


class _WarningUseCase(BaseUseCase[Literal["warn", "ok", "fail"], str]):
    """Avisa, termina sem aviso ou falha, conforme a entrada."""

    @property
    def action(self) -> str:
        return "warning_action"

    def _execute(
        self, input_dto: Literal["warn", "ok", "fail"], execution: UseCaseExecution
    ) -> str:
        if input_dto == "warn":
            execution.add_warning(_USE_CASE_WARNING)
        if input_dto == "fail":
            raise BlockedActionError(code=ErrorCode.CHECK_FAILED, message="Falha sem aviso.")
        return f"done:{input_dto}"


def test_failure_after_success_undoes_only_its_own_commands() -> None:
    events: list[str] = []
    use_case = _RepeatedUseCase(events, failing_input="cmd2")

    use_case.run("cmd1")
    use_case.run("cmd2")

    assert events == ["execute:cmd1:a", "execute:cmd2:a", "undo:cmd2"]


@pytest.mark.parametrize("second_input", ["ok", "fail"])
def test_warnings_do_not_leak_into_next_run(second_input: Literal["ok", "fail"]) -> None:
    use_case = _WarningUseCase(logger=_FakeLogger())

    first = use_case.run("warn")
    second = use_case.run(second_input)

    assert (first.warnings, second.warnings) == ((_USE_CASE_WARNING,), ())


@pytest.mark.parametrize("interruption", [KeyboardInterrupt(), SystemExit(1)], ids=repr)
def test_interruption_undoes_completed_commands_and_keeps_rising(
    interruption: BaseException,
) -> None:
    events: list[str] = []

    class _InterruptedUseCase(BaseUseCase[str, None]):
        @property
        def action(self) -> str:
            return "interrupted_action"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> None:
            execution.run_command(_RecordingReversibleCommand("cmd1", events), input_dto)
            execution.run_command(_RecordingReversibleCommand("cmd2", events), input_dto)
            execution.run_command(
                _RecordingReversibleCommand("cmd3", events, execute_error=interruption), input_dto
            )

    with pytest.raises(type(interruption)) as exc_info:
        _InterruptedUseCase(logger=_FakeLogger()).run("a")

    assert exc_info.value is interruption
    assert events == [
        "execute:cmd1:a",
        "execute:cmd2:a",
        "execute:cmd3:a",
        "undo:cmd2",
        "undo:cmd1",
    ]


def test_warning_added_by_use_case_appears_on_success() -> None:
    result = _WarningUseCase(logger=_FakeLogger()).run("warn")

    assert result.status is ResultStatus.OK
    assert result.data == "done:warn"
    assert result.warnings == (_USE_CASE_WARNING,)


def test_context_and_state_do_not_leak_into_next_run() -> None:
    initial_state = _CustomInitialState()

    class _ContextUseCase(BaseUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecReadyState,)

        @property
        def action(self) -> str:
            return "context_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            if input_dto == "sem-contexto":
                raise BlockedActionError(
                    code=ErrorCode.BRANCH_MISMATCH, message="Branch divergente."
                )
            return WorkflowContext(branch=input_dto)

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            return input_dto

    spec_ready = _SpecReadyState()
    use_case = _ContextUseCase(
        logger=_FakeLogger(),
        state_validator=_FakeStateValidator(evaluated_state=spec_ready),
        initial_state=initial_state,
    )

    first = use_case.run("proj_bootstrap")
    second = use_case.run("sem-contexto")

    assert (first.context, first.state) == (
        WorkflowContext(branch="proj_bootstrap"),
        spec_ready.to_snapshot(),
    )
    assert (second.context, second.state) == (WorkflowContext(), initial_state.to_snapshot())


def test_use_case_public_facades_export_all_contracts_and_preserve_app_exports() -> None:
    expected_use_case_exports: dict[str, object] = {
        "BaseUseCase": BaseUseCase,
        "LoggerPort": LoggerPort,
        "LoggerType": LoggerType,
        "NextActionValidator": NextActionValidator,
        "StatePreconditionValidator": StatePreconditionValidator,
        "UseCaseErrorHandler": UseCaseErrorHandler,
        "UseCaseExecution": UseCaseExecution,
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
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
