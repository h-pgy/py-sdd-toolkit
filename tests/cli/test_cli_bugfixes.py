import io
import json
import shlex
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.base.use_case.base import BaseUseCase
from py_sdd_toolkit.app.base.use_case.logger import LoggerType
from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    CorruptedStateError,
)
from py_sdd_toolkit.app.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.factory import CliRouterFactory
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter
from py_sdd_toolkit.cli.utils.json import serialize_json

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


class _SpyFormatter:
    def __init__(self, prefix: str) -> None:
        self._prefix = prefix
        self.calls: list[ResultProtocol[Any]] = []

    def __call__(self, result: ResultProtocol[Any]) -> str:
        self.calls.append(result)
        return f"{self._prefix}:{result.status.value}:{result.action}"


class _FailingUseCase(BaseUseCase[_EmptyInput, dict[str, str]]):
    def __init__(self, *, action_name: str, exc: Exception) -> None:
        super().__init__(logger_type=LoggerType.NULL)
        self._action_name = action_name
        self._exc = exc

    @property
    def action(self) -> str:
        return self._action_name

    def _execute(self, input_dto: _EmptyInput) -> dict[str, str]:
        raise self._exc


class _FailingOrchestrator(BaseOrchestrator[_EmptyInput, dict[str, str]]):
    def __init__(self, *, action_name: str, exc: Exception) -> None:
        self._action_name = action_name
        self._exc = exc

    def create_use_case(self) -> BaseUseCase[_EmptyInput, dict[str, str]]:
        return _FailingUseCase(action_name=self._action_name, exc=self._exc)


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
                result: ResultProtocol[Any],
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
                result: ResultProtocol[Any],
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


def test_cli_result_emitter_routes_non_ok_results_to_error_formatter_and_writer() -> None:
    default_formatter = _SpyFormatter("DEFAULT")
    error_formatter = _SpyFormatter("ERROR")
    custom_renderer = _SpyFormatter("CUSTOM")
    emitter = CliResultEmitter(
        default_formatter=default_formatter,
        error_formatter=error_formatter,
        result_writer=StdoutWriter(),
        error_writer=StderrWriter(),
    )

    non_ok_cases = [
        (
            ExecutionResultFactory.blocked(
                action="gate",
                error=ExecutionError(
                    code=ErrorCode.GATE_PRECONDITION_FAILED,
                    message="Bloqueado.",
                ),
            ),
            1,
            "ERROR:blocked:gate",
        ),
        (
            ExecutionResultFactory.corrupted(
                action="check",
                error=ExecutionError(
                    code=ErrorCode.INVARIANT_VIOLATION,
                    message="Corrompido.",
                ),
            ),
            2,
            "ERROR:corrupted:check",
        ),
        (
            ExecutionResultFactory.failed(
                action="run",
                error=ExecutionError(
                    code=ErrorCode.INTERNAL_ERROR,
                    message="Erro interno.",
                ),
            ),
            3,
            "ERROR:error:run",
        ),
    ]

    for result, expected_exit_code, expected_stderr in non_ok_cases:
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        cli_io = CliIO(stdout=stdout_buf, stderr=stderr_buf)

        exit_code = emitter.emit_result(result, io=cli_io, renderer=custom_renderer)

        assert exit_code == expected_exit_code
        assert stdout_buf.getvalue() == ""
        assert stderr_buf.getvalue().strip() == expected_stderr

    assert default_formatter.calls == []
    assert custom_renderer.calls == []
    assert len(error_formatter.calls) == 3

    ok_stdout = io.StringIO()
    ok_stderr = io.StringIO()
    ok_result = ExecutionResultFactory.ok(action="status", data={"ok": True})
    ok_exit_code = emitter.emit_result(
        ok_result,
        io=CliIO(stdout=ok_stdout, stderr=ok_stderr),
        renderer=custom_renderer,
    )

    assert ok_exit_code == 0
    assert ok_stderr.getvalue() == ""
    assert ok_stdout.getvalue().strip() == "CUSTOM:ok:status"
    assert len(custom_renderer.calls) == 1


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
            assert stderr_buf.getvalue() == ""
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


def test_next_action_formatter_agent_command_quotes_single_quote_safely() -> None:
    formatter = NextActionFormatter()
    params = {
        "branch": "feat/o'connor",
        "note": "a'b''c",
    }
    next_action = NextAction(
        actor=ActionActor.AGENT,
        action="plan",
        params=params,
    )

    formatted = formatter(next_action, CliMode.AGENT)
    tokens = shlex.split(formatted.command)

    assert len(tokens) == 4
    assert tokens[:3] == ["sdd_agent", "plan", "--input"]
    assert json.loads(tokens[3]) == params


def test_next_action_formatter_agent_command_neutralizes_shell_metacharacters() -> None:
    formatter = NextActionFormatter()
    params = {
        "cmd": "'; rm -rf /; echo '$(whoami)' `id` | cat > /tmp/pwn",
        "env": "$HOME/${USER}",
    }
    next_action = NextAction(
        actor=ActionActor.AGENT,
        action="verify",
        params=params,
    )

    formatted = formatter(next_action, CliMode.AGENT)
    expected_payload = serialize_json(params, sort_keys=True)

    assert formatted.command == f"sdd_agent verify --input {shlex.quote(expected_payload)}"
    tokens = shlex.split(formatted.command)
    assert len(tokens) == 4
    assert tokens[:3] == ["sdd_agent", "verify", "--input"]
    assert json.loads(tokens[3]) == params


def test_next_action_formatter_agent_command_preserves_canonical_format_for_plain_payloads() -> (
    None
):
    formatter = NextActionFormatter()
    plain_params = {"step": 2, "spec": "01_contratos_cli"}
    with_params = NextAction(
        actor=ActionActor.AGENT,
        action="plan",
        params=plain_params,
    )
    without_params = NextAction(
        actor=ActionActor.AGENT,
        action="status",
    )

    formatted_with_params = formatter(with_params, CliMode.AGENT)
    formatted_without_params = formatter(without_params, CliMode.AGENT)

    assert (
        formatted_with_params.command
        == """sdd_agent plan --input '{"spec": "01_contratos_cli", "step": 2}'"""
    )
    tokens = shlex.split(formatted_with_params.command)
    assert tokens[:3] == ["sdd_agent", "plan", "--input"]
    assert json.loads(tokens[3]) == plain_params
    assert formatted_without_params.command == "sdd_agent status"
