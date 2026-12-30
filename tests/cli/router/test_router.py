import io
import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation
from py_sdd_toolkit.application.registry.actions.exceptions import ActionNotFoundError
from py_sdd_toolkit.application.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.factory import CliRouterFactory
from py_sdd_toolkit.cli.router.ports import (
    CliModeDispatcherProtocol,
)
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.ports import (
    StdinPort,
)

_EXPECTED_ENVELOPE_KEYS = {
    "schema_version",
    "status",
    "exit_code",
    "command",
    "context",
    "state",
    "data",
    "warnings",
    "error",
    "next_action",
}


class _EmptyInput(BaseModel):
    model_config = ConfigDict(frozen=True)


class _EchoInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str = "padrao"
    count: int = 1


class _RequiredInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    target: str


class _EchoUseCase(BaseUseCase[_EchoInput, dict[str, Any]]):
    def __init__(
        self,
        *,
        action_name: str,
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__()
        self._action_name = action_name
        self._next_action = next_action

    @property
    def action(self) -> str:
        return self._action_name

    def _execute(self, input_dto: _EchoInput, execution: UseCaseExecution) -> dict[str, Any]:
        return {"name": input_dto.name, "count": input_dto.count}

    def _build_next_action(self, output: dict[str, Any]) -> NextAction | None:
        return self._next_action


class _EchoOrchestrator(BaseOrchestrator[_EchoInput, dict[str, Any]]):
    def __init__(
        self,
        *,
        context: SharedContext,
        action_name: str,
        calls: list[tuple[SharedContext, _EchoInput]],
        next_action: NextAction | None = None,
    ) -> None:
        self._context = context
        self._action_name = action_name
        self._calls = calls
        self._next_action = next_action

    def create_use_case(self) -> BaseUseCase[_EchoInput, dict[str, Any]]:
        return _EchoUseCase(
            action_name=self._action_name,
            next_action=self._next_action,
        )

    def execute(self, input_dto: _EchoInput) -> ExecutionResult[dict[str, Any]]:
        self._calls.append((self._context, input_dto))
        return super().execute(input_dto)


class _RaisingOrchestrator(BaseOrchestrator[Any, Any]):
    def __init__(self, exc: ApplicationError) -> None:
        self._exc = exc

    def create_use_case(self) -> BaseUseCase[Any, Any]:
        raise AssertionError("create_use_case() não é utilizado pelo stub de exceção.")

    def execute(self, input_dto: Any) -> ExecutionResult[Any]:
        raise self._exc


class _FailingUseCase(BaseUseCase[_EmptyInput, dict[str, str]]):
    def __init__(self, *, action_name: str, exc: Exception) -> None:
        super().__init__()
        self._action_name = action_name
        self._exc = exc

    @property
    def action(self) -> str:
        return self._action_name

    def _execute(self, input_dto: _EmptyInput, execution: UseCaseExecution) -> dict[str, str]:
        raise self._exc


class _FailingOrchestrator(BaseOrchestrator[_EmptyInput, dict[str, str]]):
    def __init__(self, *, action_name: str, exc: Exception) -> None:
        self._action_name = action_name
        self._exc = exc

    def create_use_case(self) -> BaseUseCase[_EmptyInput, dict[str, str]]:
        return _FailingUseCase(action_name=self._action_name, exc=self._exc)


class _SpyInputValidator(ActionInputValidator):
    def __init__(self) -> None:
        self.calls: list[tuple[str, str | Mapping[str, Any]]] = []

    def __call__(
        self,
        descriptor: ActionDescriptor,
        raw_payload: str | Mapping[str, Any],
    ) -> BaseModel:
        self.calls.append((descriptor.action, raw_payload))
        return super().__call__(descriptor, raw_payload)


class _FakeDispatcher(CliModeDispatcherProtocol):
    def __init__(self, exit_code: int) -> None:
        self._exit_code = exit_code
        self.calls: list[tuple[tuple[str, ...], CliIO]] = []

    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        self.calls.append((tuple(argv), io))
        return self._exit_code


def _build_shared_context() -> SharedContext:
    return SharedContext(config=AppConfig(project_root=Path("/tmp/py-sdd-router-test")))


def _build_memory_io(*, stdin: StdinPort | None = None) -> tuple[CliIO, io.StringIO, io.StringIO]:
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    cli_io = CliIO(
        stdin=stdin if stdin is not None else NullStdin(),
        stdout=stdout_buf,
        stderr=stderr_buf,
    )
    return cli_io, stdout_buf, stderr_buf


def _register_echo_action(
    registry: ActionRegistry,
    *,
    action: str = "demo",
    calls: list[tuple[SharedContext, _EchoInput]] | None = None,
    next_action: NextAction | None = None,
) -> list[tuple[SharedContext, _EchoInput]]:
    recorded = calls if calls is not None else []
    registry.register(
        ActionDescriptor(
            action=action,
            description=f"Ação de teste {action}.",
            input_model=_EchoInput,
            orchestrator_factory=lambda ctx: _EchoOrchestrator(
                context=ctx,
                action_name=action,
                calls=recorded,
                next_action=next_action,
            ),
        )
    )
    return recorded


def _build_error_router(
    *,
    human_render_calls: list[str] | None = None,
    agent_render_calls: list[str] | None = None,
) -> CliRouter:
    error_specs: dict[str, Exception] = {
        "fail_blocked": BlockedActionError(
            code=ErrorCode.GATE_PRECONDITION_FAILED,
            message="Pré-condição bloqueada pelo use case.",
            violations=(
                ErrorViolation(
                    rule="R_GATE",
                    target="TASK.md",
                    detail="Task ainda não aprovada.",
                ),
            ),
        ),
        "fail_corrupted": CorruptedStateError(
            code=ErrorCode.INVARIANT_VIOLATION,
            message="Estado corrompido detectado pelo use case.",
            violations=(
                ErrorViolation(
                    rule="R_INV",
                    target="TESTS.md",
                    detail="Hash de teste divergente.",
                ),
            ),
        ),
        "fail_error": RuntimeError("Falha interna inesperada no use case."),
    }

    registry = ActionRegistry()
    human_bindings: dict[str, CliHumanCommandBinding] = {}
    agent_bindings: dict[str, CliAgentCommandBinding] = {}

    def _make_factory(
        name: str,
        err: Exception,
    ) -> Callable[[Any], BaseOrchestrator[Any, Any]]:
        def _factory(_ctx: Any) -> BaseOrchestrator[Any, Any]:
            return _FailingOrchestrator(action_name=name, exc=err)

        return _factory

    for action_name, exc in error_specs.items():
        registry.register(
            ActionDescriptor(
                action=action_name,
                description=f"Ação de teste {action_name}",
                input_model=_EmptyInput,
                orchestrator_factory=_make_factory(action_name, exc),
            )
        )
        if human_render_calls is not None:

            def _human_render(
                result: ExecutionResult[Any],
                *,
                calls: list[str] = human_render_calls,
            ) -> str:
                calls.append(result.action)
                return f"CUSTOM_HUMAN_RENDER:{result.action}"

            human_bindings[action_name] = CliHumanCommandBinding(
                action=action_name,
                render=_human_render,
            )
        if agent_render_calls is not None:

            def _agent_render(
                result: ExecutionResult[Any],
                *,
                calls: list[str] = agent_render_calls,
            ) -> str:
                calls.append(result.action)
                return f"CUSTOM_AGENT_RENDER:{result.action}"

            agent_bindings[action_name] = CliAgentCommandBinding(
                action=action_name,
                render=_agent_render,
            )

    context = SharedContext(
        config=AppConfig(project_root=Path(".")),
        action_registry=registry,
    )
    return CliRouterFactory.create(
        context=context,
        action_registry=registry,
        human_bindings=human_bindings or None,
        agent_bindings=agent_bindings or None,
    )


def test_cli_action_executor_runs_pipeline_exposes_schema_and_propagates_errors() -> None:
    context = _build_shared_context()
    registry = ActionRegistry()
    echo_calls = _register_echo_action(registry, action="demo")

    required_calls: list[bool] = []

    def _unexpected_orchestrator_factory(_ctx: SharedContext) -> BaseOrchestrator[Any, Any]:
        required_calls.append(True)
        return _RaisingOrchestrator(InternalApplicationError("Não deveria executar."))

    registry.register(
        ActionDescriptor(
            action="strict",
            description="Ação com campo obrigatório.",
            input_model=_RequiredInput,
            orchestrator_factory=_unexpected_orchestrator_factory,
        )
    )

    spy_validator = _SpyInputValidator()
    executor = CliActionExecutor(
        context=context,
        action_registry=registry,
        input_validator=spy_validator,
    )

    result = executor(
        "demo",
        '{"name": "pipeline", "count": 4}',
        CliAgentCommandBinding(action="demo"),
    )
    assert result.is_ok
    assert result.data == {"name": "pipeline", "count": 4}
    assert echo_calls == [(context, _EchoInput(name="pipeline", count=4))]
    assert spy_validator.calls == [("demo", '{"name": "pipeline", "count": 4}')]

    assert executor.input_schema("demo") == _EchoInput.model_json_schema()

    with pytest.raises(ActionNotFoundError):
        executor("inexistente", "{}", CliAgentCommandBinding(action="inexistente"))

    with pytest.raises(BlockedActionError) as exc_info:
        executor("strict", "{}", CliAgentCommandBinding(action="strict"))
    assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT
    assert any(v.target == "target" for v in exc_info.value.violations)
    assert required_calls == []


def test_cli_router_dispatches_by_registry_supports_custom_dispatcher_and_rejects_unknown_mode(
) -> None:
    fake_human = _FakeDispatcher(exit_code=0)
    source_map: dict[CliMode, CliModeDispatcherProtocol] = {CliMode.HUMAN: fake_human}
    router = CliRouter(dispatchers=source_map)

    source_map[CliMode.AGENT] = _FakeDispatcher(exit_code=99)

    assert router.dispatch(CliMode.HUMAN, ["status", "--json"]) == 0
    assert len(fake_human.calls) == 1
    dispatched_argv, default_io = fake_human.calls[0]
    assert dispatched_argv == ("status", "--json")
    assert isinstance(default_io.stdin, NullStdin)
    assert isinstance(default_io.stdout, NullOutputStream)
    assert isinstance(default_io.stderr, NullOutputStream)

    explicit_io, _, _ = _build_memory_io()
    assert router.dispatch(CliMode.HUMAN, ["status"], io=explicit_io) == 0
    assert fake_human.calls[1] == (("status",), explicit_io)

    with pytest.raises(BlockedActionError) as exc_info:
        router.dispatch(CliMode.AGENT, ["status"])
    assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT


def test_cli_router_factory_wires_shared_registry_across_human_and_agent_modes() -> None:
    context = _build_shared_context()
    registry = ActionRegistry()
    recorded_calls = _register_echo_action(
        registry,
        action="echo",
        next_action=NextAction(
            actor=ActionActor.AGENT,
            action="gate",
            params={"task_id": "12"},
        ),
    )
    spy_validator = _SpyInputValidator()

    router = CliRouterFactory.create(
        context=context,
        action_registry=registry,
        input_validator=spy_validator,
        human_bindings={
            "echo": CliHumanCommandBinding(
                action="echo",
                parse_args=lambda args: {"name": args[0] if args else "humano", "count": 2},
            )
        },
        agent_bindings={
            "echo": CliAgentCommandBinding(action="echo"),
        },
    )

    io_h, out_h, err_h = _build_memory_io()
    assert router.dispatch(CliMode.HUMAN, ["echo", "cli"], io=io_h) == 0
    assert err_h.getvalue() == ""
    assert "[OK] echo" in out_h.getvalue()
    assert "cli" in out_h.getvalue()

    io_hj, out_hj, err_hj = _build_memory_io()
    assert router.dispatch(CliMode.HUMAN, ["--json", "echo", "json-human"], io=io_hj) == 0
    assert err_hj.getvalue() == ""
    parsed_hj = json.loads(out_hj.getvalue())
    assert parsed_hj["data"] == {"name": "json-human", "count": 2}
    assert parsed_hj["next_action"]["command"] == "sdd gate --task-id 12"

    io_a, out_a, err_a = _build_memory_io()
    assert (
        router.dispatch(
            CliMode.AGENT,
            ["echo", "--input", '{"name": "agent", "count": 5}'],
            io=io_a,
        )
        == 0
    )
    assert err_a.getvalue() == ""
    parsed_a = json.loads(out_a.getvalue())
    assert parsed_a["data"] == {"name": "agent", "count": 5}
    assert parsed_a["next_action"]["command"] == 'sdd_agent gate --input \'{"task_id": "12"}\''

    io_s, out_s, err_s = _build_memory_io()
    assert router.dispatch(CliMode.AGENT, ["schema", "echo"], io=io_s) == 0
    assert err_s.getvalue() == ""
    parsed_s = json.loads(out_s.getvalue())
    assert parsed_s["data"] == {
        "action": "echo",
        "json_schema": _EchoInput.model_json_schema(),
    }

    assert len(recorded_calls) == 3
    assert all(call_ctx is context for call_ctx, _ in recorded_calls)
    assert len(spy_validator.calls) == 3


def test_human_text_mode_writes_use_case_error_results_to_stderr_ignoring_custom_render() -> None:
    human_render_calls: list[str] = []
    router = _build_error_router(human_render_calls=human_render_calls)

    scenarios = [
        (
            "fail_blocked",
            1,
            "[BLOCKED] fail_blocked",
            ErrorCode.GATE_PRECONDITION_FAILED.value,
            "Pré-condição bloqueada pelo use case.",
        ),
        (
            "fail_corrupted",
            2,
            "[CORRUPTED] fail_corrupted",
            ErrorCode.INVARIANT_VIOLATION.value,
            "Estado corrompido detectado pelo use case.",
        ),
        (
            "fail_error",
            3,
            "[ERROR] fail_error",
            ErrorCode.INTERNAL_ERROR.value,
            "Falha interna inesperada no use case.",
        ),
    ]

    for action_name, expected_exit_code, expected_header, expected_code, expected_msg in scenarios:
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        cli_io = CliIO(stdout=stdout_buf, stderr=stderr_buf)

        exit_code = router.dispatch(CliMode.HUMAN, [action_name], io=cli_io)

        assert exit_code == expected_exit_code
        assert stdout_buf.getvalue() == ""
        stderr_output = stderr_buf.getvalue()
        assert expected_header in stderr_output
        assert expected_code in stderr_output
        assert expected_msg in stderr_output

    assert human_render_calls == []


def test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors() -> (
    None
):
    agent_render_calls: list[str] = []
    router = _build_error_router(agent_render_calls=agent_render_calls)

    scenarios = [
        ("fail_blocked", 1, ResultStatus.BLOCKED.value, ErrorCode.GATE_PRECONDITION_FAILED.value),
        ("fail_corrupted", 2, ResultStatus.CORRUPTED.value, ErrorCode.INVARIANT_VIOLATION.value),
        ("fail_error", 3, ResultStatus.ERROR.value, ErrorCode.INTERNAL_ERROR.value),
    ]

    mode_configs: tuple[tuple[CliMode, tuple[str, ...]], ...] = (
        (CliMode.HUMAN, ("--json",)),
        (CliMode.AGENT, ()),
    )

    for mode, extra_args in mode_configs:
        for action_name, expected_exit_code, expected_status, expected_code in scenarios:
            stdout_buf = io.StringIO()
            stderr_buf = io.StringIO()
            cli_io = CliIO(stdout=stdout_buf, stderr=stderr_buf)

            exit_code = router.dispatch(mode, [action_name, *extra_args], io=cli_io)

            assert exit_code == expected_exit_code
            traceback_count = 1 if action_name == "fail_error" else 0
            stderr_output = stderr_buf.getvalue()
            assert stderr_output.count("Traceback (most recent call last):") == traceback_count
            assert bool(stderr_output) is bool(traceback_count)
            raw_stdout = stdout_buf.getvalue().strip()
            assert len(raw_stdout.splitlines()) == 1
            envelope = json.loads(raw_stdout)
            assert set(envelope.keys()) == _EXPECTED_ENVELOPE_KEYS
            assert envelope["schema_version"] == "1.0"
            assert envelope["status"] == expected_status
            assert envelope["exit_code"] == expected_exit_code
            assert envelope["command"] == action_name
            assert envelope["error"]["code"] == expected_code

    assert agent_render_calls == []
