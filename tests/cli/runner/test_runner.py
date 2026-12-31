import io
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Never, TextIO

import pytest
from pydantic import BaseModel

import py_sdd_toolkit.cli.runner as runner_pkg
from conftest import CliRun
from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.application.registry.actions import ActionDescriptor, ActionRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.cli.models import CliIO, CliMode
from py_sdd_toolkit.cli.parser.models import CliAgentCommandBinding, CliHumanCommandBinding
from py_sdd_toolkit.cli.runner.factory import build_cli_runner
from py_sdd_toolkit.cli.runner.runner import CliRunner

_NEXT_ACTION = NextAction(actor=ActionActor.AGENT, action="gate", params={"task_id": "12"})
_TRACEBACK = "Traceback (most recent call last):"


class _UntouchableStdin(io.StringIO):
    """Falha se alguém o consultar."""

    def read(self, size: int | None = -1, /) -> str:
        raise AssertionError("stdin.read() não deveria ter sido chamado.")

    def isatty(self) -> bool:
        raise AssertionError("stdin.isatty() não deveria ter sido chamado.")


class _EchoInput(BaseModel):
    name: str = "padrao"


class _EchoUseCase(BaseUseCase[_EchoInput, dict[str, str]]):
    """Devolve a entrada e sugere uma próxima ação, no sucesso e no erro."""

    def __init__(self, *, blocked: bool, next_action: NextAction) -> None:
        super().__init__(
            state_validator=None,
            action_registry=None,
            skill_registry=None,
            initial_state=None,
        )
        self._blocked = blocked
        self._next_action = next_action

    @property
    def action(self) -> str:
        return "echo"

    def _execute(self, input_dto: _EchoInput, execution: UseCaseExecution) -> dict[str, str]:
        if self._blocked:
            raise BlockedActionError(
                code=ErrorCode.GATE_PRECONDITION_FAILED,
                message="bloqueado",
                next_action=self._next_action,
            )
        return {"name": input_dto.name}

    def _build_next_action(self, output: dict[str, str]) -> NextAction | None:
        return self._next_action


def _echo_context(
    *, blocked: bool = False, next_action: NextAction = _NEXT_ACTION
) -> SharedContext:
    class _EchoComposer(BaseComposer[_EchoInput, dict[str, str]]):
        use_case = _EchoUseCase

        def build(self) -> _EchoUseCase:
            return _EchoUseCase(blocked=blocked, next_action=next_action)

    registry = ActionRegistry()
    registry.register(
        ActionDescriptor[_EchoInput](
            action="echo",
            description="Ação de teste.",
            input_model=_EchoInput,
            composer=_EchoComposer,
        )
    )
    return SharedContext(
        config=AppConfig(project_root=Path("projeto-echo")), action_registry=registry
    )


def _build_runner(
    mode: CliMode,
    *,
    stdout: TextIO,
    stderr: TextIO,
    context_factory: Callable[[], SharedContext] = _echo_context,
    human: CliHumanCommandBinding | None = None,
    agent: CliAgentCommandBinding | None = None,
) -> CliRunner:
    return CliRunner(
        mode=mode,
        context_factory=context_factory,
        io=CliIO(stdin=_UntouchableStdin(), stdout=stdout, stderr=stderr),
        human_bindings={} if human is None else {human.action: human},
        agent_bindings={} if agent is None else {agent.action: agent},
    )


def _run(
    mode: CliMode,
    argv: Sequence[str],
    *,
    context_factory: Callable[[], SharedContext] = _echo_context,
    human: CliHumanCommandBinding | None = None,
    agent: CliAgentCommandBinding | None = None,
) -> CliRun:
    stdout, stderr = io.StringIO(), io.StringIO()
    runner = _build_runner(
        mode,
        stdout=stdout,
        stderr=stderr,
        context_factory=context_factory,
        human=human,
        agent=agent,
    )
    exit_code = runner.run(argv)
    return CliRun(exit_code, stdout.getvalue(), stderr.getvalue())


def _first_arg_as_name(args: Sequence[str]) -> Mapping[str, Any]:
    return {"name": args[0]}


def _alias_as_name(raw_payload: str) -> Mapping[str, Any]:
    return {"name": json.loads(raw_payload)["alias"]}


def _own_render(result: ExecutionResult[Any]) -> str:
    return f"PROPRIO:{result.action}"


def _fail(_: object) -> Never:
    raise RuntimeError("falha do binding")


def _failing_render(result: ExecutionResult[Any]) -> str:
    raise RuntimeError("falha do binding")


def _interrupt(_: object) -> Never:
    raise KeyboardInterrupt


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["echo", "ana", "--json"], id="sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", '{"alias": "ana"}'], id="sdd_agent"),
    ],
)
def test_custom_parse_args_feeds_the_action(mode: CliMode, argv: list[str]) -> None:
    result = _run(
        mode,
        argv,
        human=CliHumanCommandBinding(action="echo", parse_args=_first_arg_as_name),
        agent=CliAgentCommandBinding(action="echo", parse_args=_alias_as_name),
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["data"] == {"name": "ana"}


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["echo"], id="sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", "{}"], id="sdd_agent"),
    ],
)
def test_custom_render_writes_the_success(mode: CliMode, argv: list[str]) -> None:
    result = _run(
        mode,
        argv,
        human=CliHumanCommandBinding(action="echo", render=_own_render),
        agent=CliAgentCommandBinding(action="echo", render=_own_render),
    )

    assert result == CliRun(exit_code=0, stdout="PROPRIO:echo\n", stderr="")


@pytest.mark.parametrize(
    ("mode", "argv", "blocked"),
    [
        pytest.param(CliMode.HUMAN, ["echo", "--json"], False, id="json"),
        pytest.param(CliMode.HUMAN, ["echo"], True, id="erro_sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", "{}"], True, id="erro_sdd_agent"),
        pytest.param(CliMode.AGENT, ["schema", "echo"], False, id="schema"),
    ],
)
def test_custom_render_does_not_change_other_responses(
    mode: CliMode, argv: list[str], blocked: bool
) -> None:
    def _context() -> SharedContext:
        return _echo_context(blocked=blocked)

    customized = _run(
        mode,
        argv,
        context_factory=_context,
        human=CliHumanCommandBinding(action="echo", render=_own_render),
        agent=CliAgentCommandBinding(action="echo", render=_own_render),
    )

    assert customized == _run(mode, argv, context_factory=_context)
    assert "PROPRIO" not in customized.stdout + customized.stderr


@pytest.mark.parametrize("blocked", [False, True], ids=["sucesso", "erro"])
@pytest.mark.parametrize(
    ("mode", "argv", "command"),
    [
        pytest.param(CliMode.HUMAN, ["echo", "--json"], "sdd gate --task-id 12", id="sdd"),
        pytest.param(
            CliMode.AGENT,
            ["echo", "--input", "{}"],
            "sdd_agent gate --input '{\"task_id\": \"12\"}'",
            id="sdd_agent",
        ),
    ],
)
def test_next_action_is_written_in_the_format_of_the_mode(
    mode: CliMode, argv: list[str], command: str, blocked: bool
) -> None:
    result = _run(mode, argv, context_factory=lambda: _echo_context(blocked=blocked))

    payload = json.loads(result.stdout)
    assert payload["status"] == ("blocked" if blocked else "ok")
    assert payload["next_action"]["command"] == command


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["echo", "--json"], id="sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", "{}"], id="sdd_agent"),
    ],
)
def test_context_without_action_registry_answers_as_bootstrap(
    mode: CliMode, argv: list[str]
) -> None:
    result = _run(
        mode,
        argv,
        context_factory=lambda: SharedContext(
            config=AppConfig(project_root=Path("projeto-echo")), action_registry=None
        ),
    )

    assert (result.exit_code, result.stderr) == (3, "")
    payload = json.loads(result.stdout)
    assert payload["command"] == "bootstrap"
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
    assert "ActionRegistry" in payload["error"]["message"]


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["echo", "✓", "--json"], id="sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", '{"name": "✓"}'], id="sdd_agent"),
    ],
)
def test_success_that_stdout_cannot_encode_answers_internal_error(
    mode: CliMode, argv: list[str]
) -> None:
    written = io.BytesIO()
    stdout = io.TextIOWrapper(written, encoding="latin-1")
    runner = _build_runner(
        mode,
        stdout=stdout,
        stderr=io.StringIO(),
        human=CliHumanCommandBinding(action="echo", parse_args=_first_arg_as_name),
    )

    exit_code = runner.run(argv)

    stdout.flush()
    payload = json.loads(written.getvalue().decode("latin-1"))
    assert exit_code == 3
    assert payload["command"] == "echo"
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value


def _run_encoded(
    mode: CliMode,
    argv: Sequence[str],
    *,
    encoding: str,
    context_factory: Callable[[], SharedContext] = _echo_context,
) -> CliRun:
    """Como `_run`, com um `stdout` que só aceita o que `encoding` codifica."""
    written, stderr = io.BytesIO(), io.StringIO()
    stdout = io.TextIOWrapper(written, encoding=encoding)
    runner = _build_runner(mode, stdout=stdout, stderr=stderr, context_factory=context_factory)
    exit_code = runner.run(argv)
    stdout.flush()
    return CliRun(exit_code, written.getvalue().decode(encoding), stderr.getvalue())


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["nao_existe", "--json"], id="sdd"),
        pytest.param(CliMode.AGENT, ["nao_existe"], id="sdd_agent"),
    ],
)
def test_error_that_stdout_cannot_encode_answers_internal_error(
    mode: CliMode, argv: list[str]
) -> None:
    result = _run_encoded(mode, argv, encoding="ascii")

    payload = json.loads(result.stdout)
    assert (result.exit_code, payload["command"]) == (3, "nao_existe")
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
    assert "ActionNotFoundError" in result.stderr


def test_invalid_byte_in_action_name_answers_internal_error() -> None:
    action = "echo\udcff"

    result = _run_encoded(CliMode.AGENT, [action], encoding="utf-8")

    payload = json.loads(result.stdout)
    assert (result.exit_code, payload["command"]) == (3, action)
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
    assert "ActionNotFoundError" in result.stderr


def test_error_that_json_cannot_represent_answers_internal_error() -> None:
    next_action = NextAction(
        actor=ActionActor.AGENT, action="gate", params={"path": Path("specs")}
    )

    result = _run(
        CliMode.AGENT,
        ["echo", "--input", "{}"],
        context_factory=lambda: _echo_context(blocked=True, next_action=next_action),
    )

    payload = json.loads(result.stdout)
    assert (result.exit_code, payload["command"]) == (3, "echo")
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
    assert payload["next_action"] is None
    assert "BlockedActionError" in result.stderr


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["nao_existe", "--json"], id="sdd"),
        pytest.param(CliMode.AGENT, ["nao_existe"], id="sdd_agent"),
    ],
)
def test_error_that_can_be_written_keeps_accents_readable(
    mode: CliMode, argv: list[str]
) -> None:
    result = _run(mode, argv)

    assert (result.exit_code, result.stderr) == (1, "")
    assert "Ação não registrada" in result.stdout


def test_error_without_any_writable_stdout_is_raised() -> None:
    stdout = io.StringIO()
    stdout.close()
    runner = _build_runner(CliMode.AGENT, stdout=stdout, stderr=io.StringIO())

    with pytest.raises(ValueError, match="closed file"):
        runner.run(["nao_existe"])


@pytest.mark.parametrize(
    "binding",
    [
        pytest.param(CliHumanCommandBinding(action="echo", parse_args=_fail), id="parse_args"),
        pytest.param(CliHumanCommandBinding(action="echo", render=_failing_render), id="render"),
    ],
)
def test_text_exception_in_binding_names_the_command(binding: CliHumanCommandBinding) -> None:
    result = _run(CliMode.HUMAN, ["echo"], human=binding)

    assert (result.exit_code, result.stdout) == (3, "")
    assert result.stderr.count(_TRACEBACK) == 1
    assert result.stderr.endswith("[ERROR] echo\nErro [INTERNAL_ERROR]: falha do binding\n")


@pytest.mark.parametrize(
    "binding",
    [
        pytest.param(CliAgentCommandBinding(action="echo", parse_args=_fail), id="parse_args"),
        pytest.param(CliAgentCommandBinding(action="echo", render=_failing_render), id="render"),
    ],
)
def test_json_exception_in_binding_names_the_command(binding: CliAgentCommandBinding) -> None:
    result = _run(CliMode.AGENT, ["echo", "--input", "{}"], agent=binding)

    assert result.exit_code == 3
    assert result.stderr.count(_TRACEBACK) == 1
    payload = json.loads(result.stdout)
    assert payload["command"] == "echo"
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value


def test_keyboard_interrupt_leaves_without_response() -> None:
    stdout, stderr = io.StringIO(), io.StringIO()
    runner = _build_runner(
        CliMode.HUMAN,
        stdout=stdout,
        stderr=stderr,
        human=CliHumanCommandBinding(action="echo", parse_args=_interrupt),
    )

    with pytest.raises(KeyboardInterrupt):
        runner.run(["echo"])

    assert (stdout.getvalue(), stderr.getvalue()) == ("", "")


@pytest.mark.parametrize(
    ("mode", "argv"),
    [
        pytest.param(CliMode.HUMAN, ["echo"], id="sdd"),
        pytest.param(CliMode.AGENT, ["echo", "--input", "{}"], id="sdd_agent"),
    ],
)
def test_build_cli_runner_uses_the_given_bindings(
    monkeypatch: pytest.MonkeyPatch, mode: CliMode, argv: list[str]
) -> None:
    stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdin", _UntouchableStdin())
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(
        "py_sdd_toolkit.cli.runner.factory.build_shared_context", _echo_context
    )
    runner = build_cli_runner(
        mode,
        human_bindings={
            "echo": CliHumanCommandBinding(action="echo", render=lambda _: "do sdd")
        },
        agent_bindings={
            "echo": CliAgentCommandBinding(action="echo", render=lambda _: "do sdd_agent")
        },
    )

    exit_code = runner.run(argv)

    expected = "do sdd\n" if mode is CliMode.HUMAN else "do sdd_agent\n"
    assert (exit_code, stdout.getvalue()) == (0, expected)


def test_runner_public_facade_exports_only_the_runner_and_its_builder() -> None:
    exported = {name: getattr(runner_pkg, name) for name in runner_pkg.__all__}

    assert exported == {"CliRunner": CliRunner, "build_cli_runner": build_cli_runner}
