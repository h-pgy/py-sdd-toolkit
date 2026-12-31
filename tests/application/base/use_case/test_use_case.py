import logging
from collections.abc import Callable
from typing import Any, ClassVar, Literal, TypeVar

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.application.base as base_pkg
import py_sdd_toolkit.application.base.use_case as use_case_pkg
from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.application.commands.base import BaseCommand, IrreversibleCommand
from py_sdd_toolkit.application.enums import ResultStatus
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
from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
)
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.application.state.protocols import StateValidatorPort

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")

_USE_CASE_WARNING = WarningItem(
    code="FILE_KEPT", message="Arquivo existente mantido.", target="README.md"
)


class _UnusedComposer(BaseComposer[Any, Any]):
    use_case = BaseUseCase

    def build(self) -> BaseUseCase[Any, Any]:
        raise NotImplementedError


def _make_action_registry(action: str) -> ActionRegistry:
    registry = ActionRegistry()
    registry.register(
        ActionDescriptor(
            action=action,
            description="Ação de teste.",
            input_model=BaseModel,
            composer=_UnusedComposer,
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


class _StandaloneUseCase(BaseUseCase[TInput, TOutput]):
    """Base dos casos de uso deste arquivo: o que o teste não passa vale `None`."""

    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None = None,
        action_registry: ActionRegistry | None = None,
        skill_registry: SkillRegistry | None = None,
        initial_state: AbstractState | None = None,
    ) -> None:
        super().__init__(
            state_validator=state_validator,
            action_registry=action_registry,
            skill_registry=skill_registry,
            initial_state=initial_state,
        )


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
            cls_ref(
                state_validator=None,
                action_registry=None,
                skill_registry=None,
                initial_state=None,
            )


class _DirectUseCase(BaseUseCase[str, str]):
    """Herda o `__init__` de `BaseUseCase`, sem valor padrão no caminho."""

    @property
    def action(self) -> str:
        return "direct_action"

    def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
        return input_dto


@pytest.mark.parametrize(
    ("missing", "build"),
    [
        pytest.param(
            "state_validator",
            lambda: _DirectUseCase(  # type: ignore[call-arg]
                action_registry=None,
                skill_registry=None,
                initial_state=None,
            ),
            id="state_validator",
        ),
        pytest.param(
            "action_registry",
            lambda: _DirectUseCase(  # type: ignore[call-arg]
                state_validator=None,
                skill_registry=None,
                initial_state=None,
            ),
            id="action_registry",
        ),
        pytest.param(
            "skill_registry",
            lambda: _DirectUseCase(  # type: ignore[call-arg]
                state_validator=None,
                action_registry=None,
                initial_state=None,
            ),
            id="skill_registry",
        ),
        pytest.param(
            "initial_state",
            lambda: _DirectUseCase(  # type: ignore[call-arg]
                state_validator=None,
                action_registry=None,
                skill_registry=None,
            ),
            id="initial_state",
        ),
    ],
)
def test_use_case_without_a_dependency_cannot_be_built(
    missing: str, build: Callable[[], _DirectUseCase]
) -> None:
    with pytest.raises(TypeError, match=missing):
        build()


def test_use_case_call_delegates_to_run() -> None:
    class _EchoUseCase(_StandaloneUseCase[str, str]):
        @property
        def action(self) -> str:
            return "echo"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            return f"echo:{input_dto}"

    via_call = _EchoUseCase()("hello")
    via_run = _EchoUseCase().run("hello")

    assert via_call == via_run
    assert via_call.status is ResultStatus.OK
    assert via_call.action == "echo"
    assert via_call.data == "echo:hello"


def test_use_case_neutral_state_executes_without_validator_and_resolves_context() -> None:
    expected_context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    class _NeutralUseCase(_StandaloneUseCase[str, str]):
        @property
        def action(self) -> str:
            return "neutral_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return expected_context

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            return f"ok:{input_dto}"

    default_result = _NeutralUseCase().run("payload-1")

    assert default_result.status is ResultStatus.OK
    assert default_result.is_ok is True
    assert default_result.error is None
    assert default_result.next_action is None
    assert default_result.data == "ok:payload-1"
    assert default_result.context == expected_context
    assert default_result.state == NeutralState().to_snapshot()
    assert default_result.state.is_neutral is True

    custom_state = _CustomInitialState()
    custom_result = _NeutralUseCase(initial_state=custom_state).run("payload-2")

    assert custom_result.status is ResultStatus.OK
    assert custom_result.context == expected_context
    assert custom_result.state == custom_state.to_snapshot()
    assert custom_result.state.name == "CUSTOM_INITIAL"


def test_use_case_non_neutral_state_fails_when_state_validator_is_missing() -> None:
    executed = False

    class _ProtectedUseCase(_StandaloneUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecReadyState,)

        @property
        def action(self) -> str:
            return "protected_action"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            nonlocal executed
            executed = True
            return input_dto

    with pytest.raises(InternalApplicationError) as exc_info:
        _ProtectedUseCase(state_validator=None).run("payload")

    assert executed is False
    assert exc_info.value.status is ResultStatus.ERROR
    assert exc_info.value.code is ErrorCode.INTERNAL_ERROR
    assert "protected_action" in exc_info.value.message


def test_use_case_two_phase_state_validation_enforces_corrupted_before_blocked_and_uses_evaluated_snapshot() -> None:  # noqa: E501
    executed_inputs: list[str] = []

    class _SpecUseCase(_StandaloneUseCase[str, str]):
        required_states: ClassVar[tuple[type[AbstractState], ...]] = (_SpecReadyState,)

        @property
        def action(self) -> str:
            return "spec_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            return WorkflowContext(branch="proj_bootstrap")

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            executed_inputs.append(input_dto)
            return f"ran:{input_dto}"

    corrupted_validator = _FakeStateValidator(
        invariants_error=CorruptedStateError(message="Frontmatter inconsistente.")
    )
    with pytest.raises(CorruptedStateError) as corrupted_info:
        _SpecUseCase(state_validator=corrupted_validator).run("case-corrupted")

    assert corrupted_info.value.status is ResultStatus.CORRUPTED
    assert corrupted_info.value.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted_validator.calls == ["invariants:proj_bootstrap"]
    assert executed_inputs == []

    blocked_validator = _FakeStateValidator(
        preconditions_error=BlockedActionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Estado atual não permitido.",
        )
    )
    with pytest.raises(BlockedActionError) as blocked_info:
        _SpecUseCase(state_validator=blocked_validator).run("case-blocked")

    assert blocked_info.value.status is ResultStatus.BLOCKED
    assert blocked_info.value.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked_validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_SpecReadyState",
    ]
    assert executed_inputs == []

    evaluated_state = _SpecReadyState()
    ok_validator = _FakeStateValidator(evaluated_state=evaluated_state)
    ok_result = _SpecUseCase(state_validator=ok_validator).run("case-ok")

    assert ok_result.status is ResultStatus.OK
    assert ok_result.data == "ran:case-ok"
    assert ok_result.state == evaluated_state.to_snapshot()
    assert ok_validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_SpecReadyState",
    ]
    assert executed_inputs == ["case-ok"]


def test_application_errors_rise_with_metadata_context_state_and_warnings() -> None:
    events: list[str] = []
    violation = ErrorViolation(rule="R01", target="TASK.md", detail="Campo inválido")
    suggested = NextAction(actor=ActionActor.HUMAN, action="git status", is_external=True)
    ctx = WorkflowContext(branch="proj_bootstrap", spec_dir="specs/proj_bootstrap/01")

    class _BlockedUseCase(_StandaloneUseCase[None, None]):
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

    class _CorruptedUseCase(_StandaloneUseCase[None, None]):
        @property
        def action(self) -> str:
            return "corrupted_case"

        def _execute(self, input_dto: None, execution: UseCaseExecution) -> None:
            raise CorruptedStateError(
                message="Estado corrompido.",
                violations=(violation,),
            )

    class _InternalUseCase(_StandaloneUseCase[None, None]):
        @property
        def action(self) -> str:
            return "internal_case"

        def _execute(self, input_dto: None, execution: UseCaseExecution) -> None:
            raise InternalApplicationError("Erro interno controlado.", log_path="/tmp/internal.log")

    with pytest.raises(BlockedActionError) as blocked_info:
        _BlockedUseCase().run(None)
    blocked = blocked_info.value
    assert blocked.status is ResultStatus.BLOCKED
    assert blocked.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked.message == "Bloqueado no gate."
    assert blocked.violations == (violation,)
    assert blocked.log_path == "/tmp/gate.log"
    assert blocked.next_action == suggested
    assert blocked.context == ctx
    assert blocked.state == NeutralState().to_snapshot()
    assert [warning.code for warning in blocked.warnings] == ["ROLLBACK_IRREVERSIBLE"]

    with pytest.raises(CorruptedStateError) as corrupted_info:
        _CorruptedUseCase().run(None)
    corrupted = corrupted_info.value
    assert corrupted.status is ResultStatus.CORRUPTED
    assert corrupted.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted.violations == (violation,)

    with pytest.raises(InternalApplicationError) as internal_info:
        _InternalUseCase().run(None)
    internal = internal_info.value
    assert internal.status is ResultStatus.ERROR
    assert internal.code is ErrorCode.INTERNAL_ERROR
    assert internal.log_path == "/tmp/internal.log"


def test_unexpected_exception_rises_unwrapped_with_rollback_warnings_in_log(
    caplog: pytest.LogCaptureFixture,
) -> None:
    events: list[str] = []
    error = RuntimeError("falha inesperada")

    class _CrashingUseCase(_StandaloneUseCase[str, str]):
        @property
        def action(self) -> str:
            return "crashing_action"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            execution.run_command(_RecordingReversibleCommand("cmd1", events), "a")
            execution.run_command(_RecordingIrreversibleCommand("cmd2", events), "b")
            raise error

    with pytest.raises(RuntimeError) as exc_info:
        _CrashingUseCase().run("boom")

    assert exc_info.value is error
    assert events == ["execute:cmd1:a", "execute:cmd2:b", "undo:cmd1"]
    assert [record.levelno for record in caplog.records] == [logging.WARNING]
    assert "_RecordingIrreversibleCommand" in caplog.text


class _SuggestingUseCase(_StandaloneUseCase[NextAction, str]):
    """Roda um comando e sugere, no sucesso, a próxima ação recebida na entrada."""

    def __init__(self, events: list[str], *, action_registry: ActionRegistry) -> None:
        super().__init__(action_registry=action_registry)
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


class _FailingWithSuggestionUseCase(_StandaloneUseCase[NextAction, None]):
    """Roda um comando irreversível, se pedido, e falha sugerindo a próxima ação recebida."""

    def __init__(
        self,
        *,
        action_registry: ActionRegistry,
        skill_registry: SkillRegistry,
        run_irreversible: bool = False,
    ) -> None:
        super().__init__(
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

    with pytest.raises(BlockedActionError) as exc_info:
        use_case.run(NextAction(actor=ActionActor.AGENT, action="tdd", skill=missing_skill))

    error = exc_info.value
    assert error.status is ResultStatus.BLOCKED
    assert error.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert error.message == "Pré-condição ausente."
    assert error.next_action is None
    assert [warning.code for warning in error.warnings] == [
        "ROLLBACK_IRREVERSIBLE",
        "NEXT_ACTION_UNREGISTERED",
    ]
    assert error.warnings[1] == WarningItem(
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

    with pytest.raises(BlockedActionError) as exc_info:
        use_case.run(registered)

    assert exc_info.value.status is ResultStatus.BLOCKED
    assert exc_info.value.next_action == registered
    assert exc_info.value.warnings == ()


class _RepeatedUseCase(_StandaloneUseCase[str, str]):
    """Roda um comando com o nome recebido e falha quando a entrada é `failing_input`."""

    def __init__(self, events: list[str], *, failing_input: str) -> None:
        super().__init__()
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


class _WarningUseCase(_StandaloneUseCase[Literal["warn", "ok", "fail"], str]):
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
    with pytest.raises(BlockedActionError):
        use_case.run("cmd2")

    assert events == ["execute:cmd1:a", "execute:cmd2:a", "undo:cmd2"]


def test_warnings_do_not_leak_into_next_run() -> None:
    use_case = _WarningUseCase()

    first = use_case.run("warn")
    second = use_case.run("ok")

    assert (first.warnings, second.warnings) == ((_USE_CASE_WARNING,), ())


def test_warnings_do_not_leak_into_next_failure() -> None:
    use_case = _WarningUseCase()

    first = use_case.run("warn")
    with pytest.raises(BlockedActionError) as exc_info:
        use_case.run("fail")

    assert (first.warnings, exc_info.value.warnings) == ((_USE_CASE_WARNING,), ())


def test_application_error_rises_after_undoing_commands_in_lifo_order() -> None:
    events: list[str] = []
    error = BlockedActionError(code=ErrorCode.CHECK_FAILED, message="Falha após os comandos.")

    class _TwoCommandsUseCase(_StandaloneUseCase[str, None]):
        @property
        def action(self) -> str:
            return "two_commands_action"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> None:
            execution.run_command(_RecordingReversibleCommand("cmd1", events), input_dto)
            execution.run_command(_RecordingReversibleCommand("cmd2", events), input_dto)
            raise error

    with pytest.raises(BlockedActionError) as exc_info:
        _TwoCommandsUseCase().run("a")

    assert exc_info.value is error
    assert events == ["execute:cmd1:a", "execute:cmd2:a", "undo:cmd2", "undo:cmd1"]


def test_application_error_carries_warnings_of_use_case_rollback_and_next_action() -> None:
    class _WarnedFailureUseCase(_StandaloneUseCase[str, None]):
        @property
        def action(self) -> str:
            return "warned_failure_action"

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> None:
            execution.add_warning(_USE_CASE_WARNING)
            execution.run_command(_RecordingIrreversibleCommand("cmd1", []), input_dto)
            raise BlockedActionError(
                code=ErrorCode.CHECK_FAILED,
                message="Falha com sugestão.",
                next_action=NextAction(actor=ActionActor.AGENT, action="desconhecida"),
            )

    with pytest.raises(BlockedActionError) as exc_info:
        _WarnedFailureUseCase(action_registry=_make_action_registry("review")).run("a")

    assert exc_info.value.next_action is None
    assert [warning.code for warning in exc_info.value.warnings] == [
        "FILE_KEPT",
        "ROLLBACK_IRREVERSIBLE",
        "NEXT_ACTION_UNREGISTERED",
    ]


def test_same_error_raised_twice_does_not_accumulate_warnings() -> None:
    error = BlockedActionError(code=ErrorCode.CHECK_FAILED, message="Sempre o mesmo erro.")

    class _SameErrorUseCase(_StandaloneUseCase[WarningItem, None]):
        @property
        def action(self) -> str:
            return "same_error_action"

        def _execute(self, input_dto: WarningItem, execution: UseCaseExecution) -> None:
            execution.add_warning(input_dto)
            raise error

    use_case = _SameErrorUseCase()
    second_warning = WarningItem(code="SEGUNDO", message="Aviso da segunda execução.")

    for warning in (_USE_CASE_WARNING, second_warning):
        with pytest.raises(BlockedActionError):
            use_case.run(warning)

    assert error.warnings == (second_warning,)


@pytest.mark.parametrize("interruption", [KeyboardInterrupt(), SystemExit(1)], ids=repr)
def test_interruption_undoes_completed_commands_and_keeps_rising(
    interruption: BaseException,
) -> None:
    events: list[str] = []

    class _InterruptedUseCase(_StandaloneUseCase[str, None]):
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
        _InterruptedUseCase().run("a")

    assert exc_info.value is interruption
    assert events == [
        "execute:cmd1:a",
        "execute:cmd2:a",
        "execute:cmd3:a",
        "undo:cmd2",
        "undo:cmd1",
    ]


def test_warning_added_by_use_case_appears_on_success() -> None:
    result = _WarningUseCase().run("warn")

    assert result.status is ResultStatus.OK
    assert result.data == "done:warn"
    assert result.warnings == (_USE_CASE_WARNING,)


def test_context_and_state_do_not_leak_into_next_run() -> None:
    initial_state = _CustomInitialState()

    class _ContextUseCase(_StandaloneUseCase[str, str]):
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
        state_validator=_FakeStateValidator(evaluated_state=spec_ready),
        initial_state=initial_state,
    )

    first = use_case.run("proj_bootstrap")
    with pytest.raises(BlockedActionError) as exc_info:
        use_case.run("sem-contexto")

    assert (first.context, first.state) == (
        WorkflowContext(branch="proj_bootstrap"),
        spec_ready.to_snapshot(),
    )
    assert (exc_info.value.context, exc_info.value.state) == (
        WorkflowContext(),
        initial_state.to_snapshot(),
    )


def test_use_case_public_facades_export_all_contracts() -> None:
    expected_use_case_exports: dict[str, object] = {
        "BaseUseCase": BaseUseCase,
        "NextActionValidator": NextActionValidator,
        "StatePreconditionValidator": StatePreconditionValidator,
        "UseCaseExecution": UseCaseExecution,
    }

    assert set(use_case_pkg.__all__) == set(expected_use_case_exports.keys())
    for symbol_name, expected_obj in expected_use_case_exports.items():
        assert getattr(use_case_pkg, symbol_name, None) is expected_obj

    assert set(expected_use_case_exports.keys()).issubset(set(base_pkg.__all__))
    for symbol_name, expected_obj in expected_use_case_exports.items():
        assert getattr(base_pkg, symbol_name, None) is expected_obj


def test_resolve_context_application_errors_rise_with_initial_state() -> None:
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

    class _BlockedContextUseCase(_StandaloneUseCase[str, str]):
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

    class _CorruptedContextUseCase(_StandaloneUseCase[str, str]):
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

    validator = _FakeStateValidator()

    with pytest.raises(BlockedActionError) as blocked_info:
        _BlockedContextUseCase(state_validator=validator).run("payload-1")

    blocked = blocked_info.value
    assert executed is False
    assert validator.calls == []
    assert blocked.status is ResultStatus.BLOCKED
    assert blocked.code is ErrorCode.BRANCH_MISMATCH
    assert blocked.message == "Branch divergente."
    assert blocked.violations == (violation,)
    assert blocked.log_path == "/tmp/branch.log"
    assert blocked.next_action == suggested
    assert blocked.context == WorkflowContext()
    assert blocked.state == NeutralState().to_snapshot()

    custom_initial = _CustomInitialState()
    with pytest.raises(CorruptedStateError) as corrupted_info:
        _CorruptedContextUseCase(
            state_validator=validator,
            initial_state=custom_initial,
        ).run("payload-2")

    corrupted = corrupted_info.value
    assert executed is False
    assert validator.calls == []
    assert corrupted.status is ResultStatus.CORRUPTED
    assert corrupted.code is ErrorCode.INVARIANT_VIOLATION
    assert corrupted.message == "Metadados de contexto corrompidos."
    assert corrupted.violations == (violation,)
    assert corrupted.context == WorkflowContext()
    assert corrupted.state == custom_initial.to_snapshot()


def test_resolve_context_unexpected_exception_rises_unwrapped(
    caplog: pytest.LogCaptureFixture,
) -> None:
    executed = False
    error = RuntimeError("falha ao resolver branch")

    class _CrashingContextUseCase(_StandaloneUseCase[str, str]):
        @property
        def action(self) -> str:
            return "crashing_context_action"

        def _resolve_context(self, input_dto: str) -> WorkflowContext:
            raise error

        def _execute(self, input_dto: str, execution: UseCaseExecution) -> str:
            nonlocal executed
            executed = True
            return input_dto

    with pytest.raises(RuntimeError) as exc_info:
        _CrashingContextUseCase().run("payload")

    assert exc_info.value is error
    assert executed is False
    assert caplog.records == []


def test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot() -> None:
    executed = False
    phase1_state = _SpecInProgressState()
    resolved_context = WorkflowContext(branch="proj_bootstrap", epic="proj_bootstrap")

    class _ProtectedUseCase(_StandaloneUseCase[str, str]):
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

    with pytest.raises(BlockedActionError) as exc_info:
        _ProtectedUseCase(state_validator=validator).run("payload")

    assert executed is False
    assert validator.calls == [
        "invariants:proj_bootstrap",
        "preconditions:proj_bootstrap:_TaskReadyState",
    ]
    assert exc_info.value.status is ResultStatus.BLOCKED
    assert exc_info.value.code is ErrorCode.GATE_PRECONDITION_FAILED
    assert exc_info.value.context == resolved_context
    assert exc_info.value.state == phase1_state.to_snapshot()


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

    class _CorruptedPhase1UseCase(_StandaloneUseCase[str, str]):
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

    with pytest.raises(CorruptedStateError) as default_info:
        _CorruptedPhase1UseCase(
            state_validator=_FakeStateValidator(
                invariants_error=CorruptedStateError(message="Estado corrompido.")
            ),
        ).run("case-default")

    assert executed is False
    assert default_info.value.status is ResultStatus.CORRUPTED
    assert default_info.value.state == NeutralState().to_snapshot()

    custom_initial = _CustomInitialState()
    with pytest.raises(CorruptedStateError) as custom_info:
        _CorruptedPhase1UseCase(
            state_validator=_FakeStateValidator(
                invariants_error=CorruptedStateError(message="Estado corrompido.")
            ),
            initial_state=custom_initial,
        ).run("case-custom")

    assert executed is False
    assert custom_info.value.status is ResultStatus.CORRUPTED
    assert custom_info.value.state == custom_initial.to_snapshot()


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

    class _RefinedStateUseCase(_StandaloneUseCase[str, str]):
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
        state_validator=uc_validator,
    ).run("payload")

    assert result.status is ResultStatus.OK
    assert result.data == "ok:payload"
    assert result.state == phase2_state.to_snapshot()
    assert result.state.spec_state == phase1_state
    assert result.state.task_state == phase2_state
