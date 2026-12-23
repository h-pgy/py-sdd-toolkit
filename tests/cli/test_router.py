import ast
import io
import json
from collections.abc import Mapping, Sequence
from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel, ConfigDict

import py_sdd_toolkit.cli as cli_pkg
import py_sdd_toolkit.cli.router as router_pkg
import py_sdd_toolkit.cli.router.dispatchers as dispatchers_pkg
import py_sdd_toolkit.cli.router.emitters as emitters_pkg
import py_sdd_toolkit.cli.router.parsers as parsers_pkg
import py_sdd_toolkit.cli.router.streams as streams_pkg
from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.base.use_case.base import BaseUseCase
from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
from py_sdd_toolkit.app.registry.actions.exceptions import ActionNotFoundError
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.router.dispatchers.agent import AgentModeDispatcher
from py_sdd_toolkit.cli.router.dispatchers.human import HumanModeDispatcher
from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.emitters.error_mapper import map_application_error
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.factory import CliRouterFactory
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentInvocation,
    AgentSchemaRequest,
    HumanInvocation,
)
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.parsers.human import HumanArgvParser
from py_sdd_toolkit.cli.router.ports import (
    CliModeDispatcherProtocol,
    CliResultEmitterProtocol,
)
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams.agent_stdin import AgentStdinResolver
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.noop_writer import NoOpOutputWriter
from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.passthrough_stdin import PassthroughStdinResolver
from py_sdd_toolkit.cli.router.streams.ports import (
    OutputStreamPort,
    StdinPort,
    StdinResolverProtocol,
    StreamWriterProtocol,
)
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter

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


class _EchoInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str = "padrao"
    count: int = 1


class _RequiredInput(BaseModel):
    model_config = ConfigDict(frozen=True)

    target: str


class _SentinelStdin(StdinPort):
    def read(self, size: int = -1) -> str:
        raise AssertionError("stdin.read() não deveria ter sido chamado.")

    def isatty(self) -> bool:
        raise AssertionError("stdin.isatty() não deveria ter sido chamado.")


class _PipeStdin(StdinPort):
    def __init__(self, content: str, *, tty: bool = False) -> None:
        self._content = content
        self._tty = tty

    def read(self, size: int = -1) -> str:
        return self._content if size < 0 else self._content[:size]

    def isatty(self) -> bool:
        return self._tty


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

    def _execute(self, input_dto: _EchoInput) -> dict[str, Any]:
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


def _register_raising_action(
    registry: ActionRegistry,
    *,
    action: str,
    exc: ApplicationError,
    input_model: type[BaseModel] = _EchoInput,
) -> None:
    registry.register(
        ActionDescriptor(
            action=action,
            description=f"Ação com erro {action}.",
            input_model=input_model,
            orchestrator_factory=lambda _ctx: _RaisingOrchestrator(exc),
        )
    )


def _build_human_dispatcher(
    *,
    registry: ActionRegistry,
    context: SharedContext | None = None,
    bindings: Mapping[str, CliHumanCommandBinding] | None = None,
) -> HumanModeDispatcher:
    executor = CliActionExecutor(
        context=context or _build_shared_context(),
        action_registry=registry,
    )
    human_formatter = HumanResultFormatter()
    human_json_formatter = JsonResultFormatter(mode=CliMode.HUMAN)
    return HumanModeDispatcher(
        executor=executor,
        argv_parser=HumanArgvParser(),
        stdin_resolver=PassthroughStdinResolver[tuple[str, ...]](),
        human_emitter=CliResultEmitter(
            default_formatter=human_formatter,
            error_formatter=human_formatter,
            result_writer=StdoutWriter(),
            error_writer=StderrWriter(),
        ),
        json_emitter=CliResultEmitter(
            default_formatter=human_json_formatter,
            error_formatter=human_json_formatter,
            result_writer=StdoutWriter(),
            error_writer=StdoutWriter(),
        ),
        bindings=bindings,
    )


def _build_agent_dispatcher(
    *,
    registry: ActionRegistry,
    context: SharedContext | None = None,
    bindings: Mapping[str, CliAgentCommandBinding] | None = None,
) -> AgentModeDispatcher:
    executor = CliActionExecutor(
        context=context or _build_shared_context(),
        action_registry=registry,
    )
    agent_formatter = JsonResultFormatter(mode=CliMode.AGENT)
    return AgentModeDispatcher(
        executor=executor,
        argv_parser=AgentArgvParser(),
        stdin_resolver=AgentStdinResolver(),
        emitter=CliResultEmitter(
            default_formatter=agent_formatter,
            error_formatter=agent_formatter,
            result_writer=StdoutWriter(),
            error_writer=StdoutWriter(),
        ),
        bindings=bindings,
    )


def test_cli_io_defaults_and_null_objects_isolate_streams() -> None:
    null_stdin = NullStdin()
    null_output = NullOutputStream()

    assert null_stdin.read() == ""
    assert null_stdin.read(16) == ""
    assert null_stdin.isatty() is True
    assert null_output.write("abc") == 3

    io_a = CliIO()
    io_b = CliIO()
    assert isinstance(io_a.stdin, NullStdin)
    assert isinstance(io_a.stdout, NullOutputStream)
    assert isinstance(io_a.stderr, NullOutputStream)
    assert io_a.stdin is not io_b.stdin
    assert io_a.stdout is not io_b.stdout
    assert io_a.stderr is not io_b.stderr
    assert io_a.stdout is not io_a.stderr

    mutable_io: Any = io_a
    with pytest.raises(FrozenInstanceError):
        mutable_io.stdin = NullStdin()


def test_stdin_resolvers_passthrough_and_agent_precedence() -> None:
    sentinel_stdin = _SentinelStdin()
    passthrough = PassthroughStdinResolver[tuple[str, ...]]()
    raw_args = ("--flag", "valor")

    assert passthrough(raw_args, sentinel_stdin) == raw_args

    agent_resolver = AgentStdinResolver()
    assert agent_resolver('{"k": 1}', sentinel_stdin) == '{"k": 1}'
    assert agent_resolver("", sentinel_stdin) == ""

    pipe_with_json = _PipeStdin('{"origem": "pipe"}', tty=False)
    assert agent_resolver(None, pipe_with_json) == '{"origem": "pipe"}'

    pipe_empty = _PipeStdin("   \n\t ", tty=False)
    assert agent_resolver(None, pipe_empty) == "{}"

    assert agent_resolver(None, NullStdin()) == "{}"


def test_stream_writers_route_output_to_stdout_stderr_or_noop() -> None:
    cli_io, stdout_buf, stderr_buf = _build_memory_io()

    StdoutWriter()("linha stdout", io=cli_io)
    assert stdout_buf.getvalue() == "linha stdout\n"
    assert stderr_buf.getvalue() == ""

    StderrWriter()("linha stderr", io=cli_io)
    assert stdout_buf.getvalue() == "linha stdout\n"
    assert stderr_buf.getvalue() == "linha stderr\n"

    NoOpOutputWriter()("descartado", io=cli_io)
    assert stdout_buf.getvalue() == "linha stdout\n"
    assert stderr_buf.getvalue() == "linha stderr\n"


def test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position() -> None:
    parser = HumanArgvParser()

    assert parser([]) == HumanInvocation(action=None, args=(), as_json=False)
    assert parser(["--json"]) == HumanInvocation(action=None, args=(), as_json=True)
    assert parser(["--json", "status", "--all"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parser(["status", "--all", "--json"]) == HumanInvocation(
        action="status",
        args=("--all",),
        as_json=True,
    )
    assert parser(["status", "--json", "--all", "extra"]) == HumanInvocation(
        action="status",
        args=("--all", "extra"),
        as_json=True,
    )
    invocation = parser(["status", "--all"])
    assert invocation == HumanInvocation(action="status", args=("--all",), as_json=False)

    mutable_invocation: Any = invocation
    with pytest.raises(FrozenInstanceError):
        mutable_invocation.as_json = True


def test_agent_argv_parser_parses_schema_and_action_invocations() -> None:
    parser = AgentArgvParser()

    schema_prefix = parser(["schema", "demo"])
    schema_flag = parser(["demo", "--schema"])
    action_without_input = parser(["demo"])
    action_with_input = parser(["demo", "--input", '{"name": "ok"}'])

    assert schema_prefix == AgentSchemaRequest(action="demo")
    assert schema_flag == AgentSchemaRequest(action="demo")
    assert action_without_input == AgentActionInvocation(action="demo", raw_input=None)
    assert action_with_input == AgentActionInvocation(
        action="demo",
        raw_input='{"name": "ok"}',
    )

    mutable_schema: Any = schema_prefix
    with pytest.raises(FrozenInstanceError):
        mutable_schema.action = "outro"

    mutable_action: Any = action_with_input
    with pytest.raises(FrozenInstanceError):
        mutable_action.raw_input = None


def test_agent_argv_parser_rejects_invalid_invocations_and_flags() -> None:
    parser = AgentArgvParser()
    invalid_cases: list[list[str]] = [
        [],
        ["schema"],
        ["schema", "demo", "extra"],
        ["--schema"],
        ["demo", "--schema", "--input", "{}"],
        ["demo", "--input"],
        ["demo", "--input", "{}", "--input", "{}"],
        ["demo", "--desconhecida"],
        ["demo", "posicional_extra"],
        ["--flag", "demo"],
    ]

    for argv in invalid_cases:
        with pytest.raises(BlockedActionError) as exc_info:
            parser(argv)
        assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT
        assert exc_info.value.status == ResultStatus.BLOCKED


def test_map_application_error_preserves_status_metadata_and_next_action() -> None:
    violation = ErrorViolation(rule="required", target="spec", detail="ausente")
    next_action = NextAction(actor=ActionActor.AGENT, action="gate")

    blocked_exc = BlockedActionError(
        code=ErrorCode.GATE_PRECONDITION_FAILED,
        message="Pré-condição falhou.",
        violations=(violation,),
        log_path="/tmp/blocked.log",
        next_action=next_action,
    )
    corrupted_exc = CorruptedStateError(
        message="Estado inconsistente.",
        violations=(violation,),
        next_action=next_action,
    )
    internal_exc = InternalApplicationError("Falha interna.", log_path="/tmp/internal.log")

    blocked_res = map_application_error("demo", blocked_exc)
    corrupted_res = map_application_error("demo", corrupted_exc)
    internal_res = map_application_error("demo", internal_exc)

    assert blocked_res.action == "demo"
    assert blocked_res.status == ResultStatus.BLOCKED
    assert blocked_res.error is not None
    assert blocked_res.error.code == ErrorCode.GATE_PRECONDITION_FAILED
    assert blocked_res.error.message == "Pré-condição falhou."
    assert blocked_res.error.violations == (violation,)
    assert blocked_res.error.log_path == "/tmp/blocked.log"
    assert blocked_res.next_action == next_action

    assert corrupted_res.action == "demo"
    assert corrupted_res.status == ResultStatus.CORRUPTED
    assert corrupted_res.error is not None
    assert corrupted_res.error.code == ErrorCode.INVARIANT_VIOLATION
    assert corrupted_res.error.violations == (violation,)
    assert corrupted_res.next_action == next_action

    assert internal_res.action == "demo"
    assert internal_res.status == ResultStatus.ERROR
    assert internal_res.error is not None
    assert internal_res.error.code == ErrorCode.INTERNAL_ERROR
    assert internal_res.error.log_path == "/tmp/internal.log"


def test_cli_result_emitter_composes_formatters_writers_and_renderer_override() -> None:
    def _default_fmt(result: ResultProtocol[Any]) -> str:
        return f"DEFAULT:{result.action}:{result.status.value}"

    def _custom_fmt(result: ResultProtocol[Any]) -> str:
        return f"CUSTOM:{result.action}:{result.status.value}"

    def _error_fmt(result: ResultProtocol[Any]) -> str:
        code = result.error.code.value if result.error is not None else "NONE"
        return f"ERR:{result.action}:{result.status.value}:{code}"

    emitter = CliResultEmitter(
        default_formatter=_default_fmt,
        error_formatter=_error_fmt,
        result_writer=StdoutWriter(),
        error_writer=StderrWriter(),
    )
    ok_result = ExecutionResultFactory.ok(action="status")

    io_default, stdout_default, stderr_default = _build_memory_io()
    assert emitter.emit_result(ok_result, io=io_default) == 0
    assert stdout_default.getvalue() == "DEFAULT:status:ok\n"
    assert stderr_default.getvalue() == ""

    io_custom, stdout_custom, stderr_custom = _build_memory_io()
    assert emitter.emit_result(ok_result, io=io_custom, renderer=_custom_fmt) == 0
    assert stdout_custom.getvalue() == "CUSTOM:status:ok\n"
    assert stderr_custom.getvalue() == ""

    error_cases: list[tuple[ApplicationError, int, str]] = [
        (
            BlockedActionError(code=ErrorCode.INVALID_ARGUMENT, message="inválido"),
            1,
            "ERR:status:blocked:INVALID_ARGUMENT\n",
        ),
        (
            CorruptedStateError(message="corrompido"),
            2,
            "ERR:status:corrupted:INVARIANT_VIOLATION\n",
        ),
        (
            InternalApplicationError("erro interno"),
            3,
            "ERR:status:error:INTERNAL_ERROR\n",
        ),
    ]
    for exc, expected_code, expected_stderr in error_cases:
        io_err, stdout_err, stderr_err = _build_memory_io()
        assert emitter.emit_error("status", exc, io=io_err) == expected_code
        assert stdout_err.getvalue() == ""
        assert stderr_err.getvalue() == expected_stderr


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


def test_human_mode_dispatcher_executes_with_custom_and_default_bindings() -> None:
    registry = ActionRegistry()
    custom_calls = _register_echo_action(registry, action="custom")
    default_calls = _register_echo_action(registry, action="plain")

    def _parse_custom(args: Sequence[str]) -> Mapping[str, Any]:
        return {"name": args[0], "count": len(args)}

    def _render_custom(result: ResultProtocol[Any]) -> str:
        return f"CUSTOM_RENDER:{result.action}:{result.data}"

    dispatcher = _build_human_dispatcher(
        registry=registry,
        bindings={
            "custom": CliHumanCommandBinding(
                action="custom",
                parse_args=_parse_custom,
                render=_render_custom,
            )
        },
    )

    io_custom, stdout_custom, stderr_custom = _build_memory_io(stdin=_SentinelStdin())
    code_custom = dispatcher(["custom", "alpha", "beta"], io=io_custom)
    assert code_custom == 0
    assert stderr_custom.getvalue() == ""
    assert stdout_custom.getvalue() == "CUSTOM_RENDER:custom:{'name': 'alpha', 'count': 2}\n"
    assert len(custom_calls) == 1
    assert custom_calls[0][1] == _EchoInput(name="alpha", count=2)

    io_plain, stdout_plain, stderr_plain = _build_memory_io(stdin=_SentinelStdin())
    code_plain = dispatcher(["plain"], io=io_plain)
    assert code_plain == 0
    assert stderr_plain.getvalue() == ""
    assert "[OK] plain" in stdout_plain.getvalue()
    assert len(default_calls) == 1
    assert default_calls[0][1] == _EchoInput(name="padrao", count=1)


def test_human_mode_dispatcher_supports_json_mode_and_error_streams() -> None:
    registry = ActionRegistry()
    _register_echo_action(
        registry,
        action="demo",
        next_action=NextAction(
            actor=ActionActor.AGENT,
            action="gate",
            params={"task_id": "12"},
        ),
    )
    _register_raising_action(
        registry,
        action="blocked_cmd",
        exc=BlockedActionError(code=ErrorCode.GATE_PRECONDITION_FAILED, message="bloqueado"),
    )
    _register_raising_action(
        registry,
        action="corrupted_cmd",
        exc=CorruptedStateError(message="corrompido"),
    )
    _register_raising_action(
        registry,
        action="error_cmd",
        exc=InternalApplicationError("erro interno"),
    )

    dispatcher = _build_human_dispatcher(
        registry=registry,
        bindings={
            "demo": CliHumanCommandBinding(
                action="demo",
                render=lambda _res: "NAO_USAR_EM_JSON",
            )
        },
    )

    for argv in (["--json", "demo"], ["demo", "--json"]):
        cli_io, stdout_buf, stderr_buf = _build_memory_io()
        assert dispatcher(argv, io=cli_io) == 0
        assert stderr_buf.getvalue() == ""
        parsed = json.loads(stdout_buf.getvalue())
        assert set(parsed.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert parsed["status"] == "ok"
        assert parsed["exit_code"] == 0
        assert parsed["command"] == "demo"
        assert parsed["next_action"]["command"] == "sdd gate --task-id 12"

    io_missing_text, stdout_mt, stderr_mt = _build_memory_io()
    assert dispatcher([], io=io_missing_text) == 1
    assert stdout_mt.getvalue() == ""
    assert "[BLOCKED] cli" in stderr_mt.getvalue()
    assert "INVALID_ARGUMENT" in stderr_mt.getvalue()

    io_missing_json, stdout_mj, stderr_mj = _build_memory_io()
    assert dispatcher(["--json"], io=io_missing_json) == 1
    assert stderr_mj.getvalue() == ""
    parsed_missing = json.loads(stdout_mj.getvalue())
    assert parsed_missing["status"] == "blocked"
    assert parsed_missing["exit_code"] == 1
    assert parsed_missing["command"] == "cli"
    assert parsed_missing["error"]["code"] == "INVALID_ARGUMENT"

    error_matrix = [
        ("blocked_cmd", 1, "blocked", "GATE_PRECONDITION_FAILED"),
        ("corrupted_cmd", 2, "corrupted", "INVARIANT_VIOLATION"),
        ("error_cmd", 3, "error", "INTERNAL_ERROR"),
    ]
    for action_name, expected_exit, expected_status, expected_code in error_matrix:
        io_h, out_h, err_h = _build_memory_io()
        assert dispatcher([action_name], io=io_h) == expected_exit
        assert out_h.getvalue() == ""
        assert expected_code in err_h.getvalue()

        io_j, out_j, err_j = _build_memory_io()
        assert dispatcher([action_name, "--json"], io=io_j) == expected_exit
        assert err_j.getvalue() == ""
        parsed_err = json.loads(out_j.getvalue())
        assert parsed_err["status"] == expected_status
        assert parsed_err["exit_code"] == expected_exit
        assert parsed_err["command"] == action_name
        assert parsed_err["error"]["code"] == expected_code


def test_agent_mode_dispatcher_serves_input_schema_in_both_syntaxes() -> None:
    registry = ActionRegistry()
    _register_echo_action(registry, action="demo")
    dispatcher = _build_agent_dispatcher(registry=registry)
    expected_schema = _EchoInput.model_json_schema()

    for argv in (["schema", "demo"], ["demo", "--schema"]):
        cli_io, stdout_buf, stderr_buf = _build_memory_io()
        assert dispatcher(argv, io=cli_io) == 0
        assert stderr_buf.getvalue() == ""
        parsed = json.loads(stdout_buf.getvalue())
        assert set(parsed.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert parsed["status"] == "ok"
        assert parsed["exit_code"] == 0
        assert parsed["command"] == "demo"
        assert parsed["data"] == {"action": "demo", "json_schema": expected_schema}

    io_missing, stdout_missing, stderr_missing = _build_memory_io()
    assert dispatcher(["schema", "inexistente"], io=io_missing) == 1
    assert stderr_missing.getvalue() == ""
    parsed_missing = json.loads(stdout_missing.getvalue())
    assert parsed_missing["status"] == "blocked"
    assert parsed_missing["exit_code"] == 1
    assert parsed_missing["command"] == "inexistente"
    assert parsed_missing["error"]["code"] == "INVALID_ARGUMENT"


def test_agent_mode_dispatcher_executes_from_flag_stdin_and_default_payload() -> None:
    registry = ActionRegistry()
    _register_echo_action(registry, action="demo")
    _register_echo_action(registry, action="custom")

    def _custom_parse(raw_payload: str) -> Mapping[str, Any]:
        loaded = json.loads(raw_payload)
        return {"name": loaded["alias"], "count": 7}

    def _custom_render(result: ResultProtocol[Any]) -> str:
        return json.dumps(
            {"custom_agent": True, "action": result.action, "data": result.data},
            ensure_ascii=False,
        )

    dispatcher = _build_agent_dispatcher(
        registry=registry,
        bindings={
            "custom": CliAgentCommandBinding(
                action="custom",
                parse_args=_custom_parse,
                render=_custom_render,
            )
        },
    )

    io_flag, out_flag, err_flag = _build_memory_io(stdin=_SentinelStdin())
    assert dispatcher(["demo", "--input", '{"name": "flag", "count": 2}'], io=io_flag) == 0
    assert err_flag.getvalue() == ""
    assert json.loads(out_flag.getvalue())["data"] == {"name": "flag", "count": 2}

    io_pipe, out_pipe, err_pipe = _build_memory_io(
        stdin=_PipeStdin('{"name": "pipe", "count": 3}', tty=False)
    )
    assert dispatcher(["demo"], io=io_pipe) == 0
    assert err_pipe.getvalue() == ""
    assert json.loads(out_pipe.getvalue())["data"] == {"name": "pipe", "count": 3}

    io_tty, out_tty, err_tty = _build_memory_io(stdin=NullStdin())
    assert dispatcher(["demo"], io=io_tty) == 0
    assert err_tty.getvalue() == ""
    assert json.loads(out_tty.getvalue())["data"] == {"name": "padrao", "count": 1}

    io_custom, out_custom, err_custom = _build_memory_io()
    assert dispatcher(["custom", "--input", '{"alias": "adaptado"}'], io=io_custom) == 0
    assert err_custom.getvalue() == ""
    assert json.loads(out_custom.getvalue()) == {
        "custom_agent": True,
        "action": "custom",
        "data": {"name": "adaptado", "count": 7},
    }


def test_agent_mode_dispatcher_maps_all_application_errors_to_json_stdout() -> None:
    registry = ActionRegistry()
    _register_raising_action(
        registry,
        action="strict",
        exc=InternalApplicationError("não alcançável"),
        input_model=_RequiredInput,
    )
    _register_raising_action(
        registry,
        action="corrupted_cmd",
        exc=CorruptedStateError(message="estado corrompido"),
    )
    _register_raising_action(
        registry,
        action="error_cmd",
        exc=InternalApplicationError("falha interna"),
    )
    dispatcher = _build_agent_dispatcher(registry=registry)

    io_argv, out_argv, err_argv = _build_memory_io()
    assert dispatcher(["strict", "--flag-ruim"], io=io_argv) == 1
    assert err_argv.getvalue() == ""
    parsed_argv = json.loads(out_argv.getvalue())
    assert set(parsed_argv.keys()) == _EXPECTED_ENVELOPE_KEYS
    assert parsed_argv["command"] == "agent"
    assert parsed_argv["status"] == "blocked"
    assert parsed_argv["error"]["code"] == "INVALID_ARGUMENT"

    io_unknown, out_unknown, err_unknown = _build_memory_io()
    assert dispatcher(["nao_existe"], io=io_unknown) == 1
    assert err_unknown.getvalue() == ""
    parsed_unknown = json.loads(out_unknown.getvalue())
    assert parsed_unknown["command"] == "nao_existe"
    assert parsed_unknown["status"] == "blocked"
    assert parsed_unknown["error"]["code"] == "INVALID_ARGUMENT"

    for payload in ("{invalido", "{}"):
        io_bad, out_bad, err_bad = _build_memory_io()
        assert dispatcher(["strict", "--input", payload], io=io_bad) == 1
        assert err_bad.getvalue() == ""
        parsed_bad = json.loads(out_bad.getvalue())
        assert set(parsed_bad.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert parsed_bad["command"] == "strict"
        assert parsed_bad["status"] == "blocked"
        assert parsed_bad["error"]["code"] == "INVALID_ARGUMENT"
        assert len(parsed_bad["error"]["violations"]) >= 1

    io_corrupted, out_corrupted, err_corrupted = _build_memory_io()
    assert dispatcher(["corrupted_cmd"], io=io_corrupted) == 2
    assert err_corrupted.getvalue() == ""
    parsed_corrupted = json.loads(out_corrupted.getvalue())
    assert parsed_corrupted["status"] == "corrupted"
    assert parsed_corrupted["exit_code"] == 2
    assert parsed_corrupted["command"] == "corrupted_cmd"

    io_error, out_error, err_error = _build_memory_io()
    assert dispatcher(["error_cmd"], io=io_error) == 3
    assert err_error.getvalue() == ""
    parsed_error = json.loads(out_error.getvalue())
    assert parsed_error["status"] == "error"
    assert parsed_error["exit_code"] == 3
    assert parsed_error["command"] == "error_cmd"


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


def test_cli_router_protocols_inheritance_thin_call_and_facade_boundaries() -> None:
    protocol_methods: list[tuple[type[Any], str]] = [
        (StdinPort, "read"),
        (StdinPort, "isatty"),
        (OutputStreamPort, "write"),
        (StdinResolverProtocol, "__call__"),
        (StreamWriterProtocol, "__call__"),
        (CliResultEmitterProtocol, "emit_result"),
        (CliResultEmitterProtocol, "emit_error"),
        (CliModeDispatcherProtocol, "__call__"),
    ]
    for protocol_cls, method_name in protocol_methods:
        method = getattr(protocol_cls, method_name)
        assert getattr(method, "__isabstractmethod__", False) is True

    concrete_inheritance: list[tuple[type[Any], type[Any]]] = [
        (NullStdin, StdinPort),
        (NullOutputStream, OutputStreamPort),
        (PassthroughStdinResolver, StdinResolverProtocol),
        (AgentStdinResolver, StdinResolverProtocol),
        (StdoutWriter, StreamWriterProtocol),
        (StderrWriter, StreamWriterProtocol),
        (NoOpOutputWriter, StreamWriterProtocol),
        (CliResultEmitter, CliResultEmitterProtocol),
        (HumanModeDispatcher, CliModeDispatcherProtocol),
        (AgentModeDispatcher, CliModeDispatcherProtocol),
    ]
    for concrete_cls, protocol_cls in concrete_inheritance:
        assert protocol_cls in concrete_cls.__mro__

    expected_streams: dict[str, object] = {
        "AgentStdinResolver": AgentStdinResolver,
        "CliIO": CliIO,
        "NoOpOutputWriter": NoOpOutputWriter,
        "NullOutputStream": NullOutputStream,
        "NullStdin": NullStdin,
        "OutputStreamPort": OutputStreamPort,
        "PassthroughStdinResolver": PassthroughStdinResolver,
        "StderrWriter": StderrWriter,
        "StdinPort": StdinPort,
        "StdinResolverProtocol": StdinResolverProtocol,
        "StdoutWriter": StdoutWriter,
        "StreamWriterProtocol": StreamWriterProtocol,
    }
    expected_parsers: dict[str, object] = {
        "AgentArgvParser": AgentArgvParser,
        "HumanArgvParser": HumanArgvParser,
    }
    expected_emitters: dict[str, object] = {
        "CliResultEmitter": CliResultEmitter,
        "map_application_error": map_application_error,
    }
    expected_dispatchers: dict[str, object] = {
        "AgentModeDispatcher": AgentModeDispatcher,
        "HumanModeDispatcher": HumanModeDispatcher,
    }
    expected_router: dict[str, object] = {
        "AgentActionInvocation": AgentActionInvocation,
        "AgentInvocation": AgentInvocation,
        "AgentSchemaRequest": AgentSchemaRequest,
        "CliActionExecutor": CliActionExecutor,
        "CliModeDispatcherProtocol": CliModeDispatcherProtocol,
        "CliResultEmitterProtocol": CliResultEmitterProtocol,
        "CliRouter": CliRouter,
        "CliRouterFactory": CliRouterFactory,
        "HumanInvocation": HumanInvocation,
        **expected_streams,
        **expected_parsers,
        **expected_emitters,
        **expected_dispatchers,
    }

    facade_checks = [
        (streams_pkg, expected_streams),
        (parsers_pkg, expected_parsers),
        (emitters_pkg, expected_emitters),
        (dispatchers_pkg, expected_dispatchers),
        (router_pkg, expected_router),
        (cli_pkg, expected_router),
    ]
    for pkg, expected_exports in facade_checks:
        assert set(expected_exports.keys()).issubset(set(pkg.__all__))
        for name, expected_obj in expected_exports.items():
            assert getattr(pkg, name, None) is expected_obj

    router_dir = Path(router_pkg.__file__ or "").parent
    py_files = sorted(router_dir.rglob("*.py"))
    assert py_files

    disallowed_call_nodes = (
        ast.If,
        ast.For,
        ast.AsyncFor,
        ast.While,
        ast.Try,
        ast.TryStar,
        ast.Match,
    )
    checked_callables = 0
    for py_file in py_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name != "sys"
                    assert not alias.name.startswith("py_sdd_toolkit.services")
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                assert node.module != "sys"
                assert not node.module.startswith("py_sdd_toolkit.services")
            elif isinstance(node, ast.ClassDef) and py_file.name != "ports.py":
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == "__call__":
                        checked_callables += 1
                        for sub in ast.walk(item):
                            assert not isinstance(sub, disallowed_call_nodes)
                        private_calls = [
                            sub
                            for sub in ast.walk(item)
                            if isinstance(sub, ast.Call)
                            and isinstance(sub.func, ast.Attribute)
                            and isinstance(sub.func.value, ast.Name)
                            and sub.func.value.id == "self"
                            and sub.func.attr.startswith("_")
                        ]
                        assert private_calls, (
                            f"{node.name}.__call__ em {py_file.name} deve delegar "
                            "para método privado semântico."
                        )

    assert checked_callables >= 10
