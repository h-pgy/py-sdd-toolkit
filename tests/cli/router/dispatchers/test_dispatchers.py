import io
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.router.dispatchers.agent import AgentModeDispatcher
from py_sdd_toolkit.cli.router.dispatchers.human import HumanModeDispatcher
from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.parsers.human import HumanArgvParser
from py_sdd_toolkit.cli.router.streams.agent_stdin import AgentStdinResolver
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.passthrough_stdin import PassthroughStdinResolver
from py_sdd_toolkit.cli.router.streams.ports import StdinPort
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
