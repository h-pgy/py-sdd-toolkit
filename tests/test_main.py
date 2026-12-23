import ast
import io
import json
import sys
from collections.abc import Sequence
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import MappingProxyType
from typing import Any, cast

import pytest

import py_sdd_toolkit.app as app_pkg
import py_sdd_toolkit.cli as cli_pkg
import py_sdd_toolkit.cli.runner as runner_pkg
import py_sdd_toolkit.main as main_mod
from py_sdd_toolkit.app.bootstrap import SharedContextFactory
from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.runner.error_handler import CliBootstrapErrorHandler
from py_sdd_toolkit.cli.runner.factory import CliRunnerFactory
from py_sdd_toolkit.cli.runner.io_factories import (
    DEFAULT_MODE_SPECS,
    build_agent_io,
    build_human_io,
)
from py_sdd_toolkit.cli.runner.models import CliModeSpec
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)
from py_sdd_toolkit.cli.runner.runner import CliRunner
from py_sdd_toolkit.main import main, main_agent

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


class _SpyErrorHandler(CliBootstrapErrorHandlerProtocol):
    def __init__(self, exit_code: int = 3) -> None:
        self._exit_code = exit_code
        self.calls: list[tuple[Exception, CliMode, bool, CliIO]] = []

    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        self.calls.append((exc, mode, as_json, io))
        return self._exit_code


class _RecordingRouter(CliRouter):
    def __init__(self, *, exit_code: int = 0, error: Exception | None = None) -> None:
        super().__init__(dispatchers={})
        self._exit_code = exit_code
        self._error = error
        self.calls: list[tuple[CliMode, list[str], CliIO | None]] = []

    def dispatch(
        self,
        mode: CliMode,
        argv: Sequence[str],
        *,
        io: CliIO | None = None,
    ) -> int:
        self.calls.append((mode, list(argv), io))
        if self._error is not None:
            raise self._error
        return self._exit_code


class _StubHumanFormatter:
    def __init__(self, rendered: str) -> None:
        self._rendered = rendered
        self.received: list[ResultProtocol[Any]] = []

    def __call__(self, result: ResultProtocol[Any]) -> str:
        self.received.append(result)
        return self._rendered


class _RecordingWriter:
    def __init__(self) -> None:
        self.entries: list[tuple[str, CliIO]] = []

    def __call__(self, payload: str, *, io: CliIO) -> None:
        self.entries.append((payload, io))


def _raise_with_traceback(message: str) -> RuntimeError:
    try:
        raise RuntimeError(message)
    except RuntimeError as exc:
        return exc


def test_shared_context_factory_creates_isolated_context_per_invocation(
    tmp_path: Path,
) -> None:
    ctx_a = SharedContextFactory.create()
    ctx_b = SharedContextFactory.create()

    assert isinstance(ctx_a, SharedContext)
    assert ctx_a.config.project_root == Path.cwd()
    assert ctx_a.config.debug is False
    assert ctx_a.state_validator is None
    assert isinstance(ctx_a.action_registry, ActionRegistry)
    assert isinstance(ctx_a.skill_registry, SkillRegistry)
    assert ctx_a is not ctx_b
    assert ctx_a.action_registry is not ctx_b.action_registry
    assert ctx_a.skill_registry is not ctx_b.skill_registry

    ctx_a.skill_registry.register(SkillDescriptor(name="sdd-demo", description="Skill demo"))
    assert ctx_b.skill_registry is not None
    assert not ctx_b.skill_registry.has("sdd-demo")

    ctx_custom = SharedContextFactory.create(project_root=tmp_path, debug=True)
    assert ctx_custom.config.project_root == tmp_path
    assert ctx_custom.config.debug is True


def test_build_human_io_and_build_agent_io_bind_process_streams(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_stdin = io.StringIO('{"ok": true}')
    fake_stdout = io.StringIO()
    fake_stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdin", fake_stdin)
    monkeypatch.setattr(sys, "stdout", fake_stdout)
    monkeypatch.setattr(sys, "stderr", fake_stderr)

    human_io = build_human_io()
    assert isinstance(human_io.stdin, NullStdin)
    assert human_io.stdout is fake_stdout
    assert human_io.stderr is fake_stderr

    agent_io = build_agent_io()
    assert agent_io.stdin is fake_stdin
    assert agent_io.stdout is fake_stdout
    assert agent_io.stderr is fake_stderr


def test_cli_mode_spec_and_default_mode_specs_are_immutable() -> None:
    assert isinstance(DEFAULT_MODE_SPECS, MappingProxyType)
    assert set(DEFAULT_MODE_SPECS.keys()) == {CliMode.HUMAN, CliMode.AGENT}

    human_spec = DEFAULT_MODE_SPECS[CliMode.HUMAN]
    agent_spec = DEFAULT_MODE_SPECS[CliMode.AGENT]
    assert human_spec.io_factory is build_human_io
    assert human_spec.force_json_errors is False
    assert agent_spec.io_factory is build_agent_io
    assert agent_spec.force_json_errors is True

    with pytest.raises(FrozenInstanceError):
        cast(Any, human_spec).force_json_errors = True

    with pytest.raises(TypeError):
        cast(Any, DEFAULT_MODE_SPECS)[CliMode.HUMAN] = CliModeSpec(io_factory=build_agent_io)


@pytest.mark.parametrize(
    ("mode", "as_json"),
    [
        (CliMode.AGENT, False),
        (CliMode.HUMAN, True),
    ],
)
def test_bootstrap_error_handler_emits_json_stdout_and_traceback_stderr(
    mode: CliMode,
    as_json: bool,
) -> None:
    handler = CliBootstrapErrorHandler()
    stdout = io.StringIO()
    stderr = io.StringIO()
    cli_io = CliIO(stdout=stdout, stderr=stderr)
    exc = _raise_with_traceback("falha inesperada")

    exit_code = handler(exc, mode=mode, as_json=as_json, io=cli_io)

    assert exit_code == 3
    assert "Traceback" in stderr.getvalue()
    assert "falha inesperada" in stderr.getvalue()

    payload = json.loads(stdout.getvalue())
    assert set(payload.keys()) == _EXPECTED_ENVELOPE_KEYS
    assert payload["status"] == "error"
    assert payload["exit_code"] == 3
    assert payload["command"] == "bootstrap"
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
    assert payload["error"]["message"] == "falha inesperada"


def test_bootstrap_error_handler_emits_human_error_in_stderr_for_text_mode() -> None:
    exc = _raise_with_traceback("falha textual")

    default_stdout = io.StringIO()
    default_stderr = io.StringIO()
    default_code = CliBootstrapErrorHandler()(
        exc,
        mode=CliMode.HUMAN,
        as_json=False,
        io=CliIO(stdout=default_stdout, stderr=default_stderr),
    )

    assert default_code == 3
    assert default_stdout.getvalue() == ""
    assert "Traceback" in default_stderr.getvalue()
    assert "[ERROR] bootstrap" in default_stderr.getvalue()
    assert "INTERNAL_ERROR" in default_stderr.getvalue()
    assert "falha textual" in default_stderr.getvalue()

    custom_writer = _RecordingWriter()
    custom_formatter = _StubHumanFormatter("ERRO-CUSTOMIZADO")
    custom_stdout = io.StringIO()
    custom_stderr = io.StringIO()
    custom_io = CliIO(stdout=custom_stdout, stderr=custom_stderr)
    custom_code = CliBootstrapErrorHandler(
        stderr_writer=custom_writer,
        human_formatter=custom_formatter,
    )(exc, mode=CliMode.HUMAN, as_json=False, io=custom_io)

    assert custom_code == 3
    assert custom_stdout.getvalue() == ""
    assert len(custom_formatter.received) == 1
    assert custom_formatter.received[0].action == "bootstrap"
    assert custom_writer.entries == [("ERRO-CUSTOMIZADO", custom_io)]


def test_cli_runner_resolves_argv_and_dispatches_with_fresh_io_and_router(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    created_ios: list[CliIO] = []
    created_routers: list[_RecordingRouter] = []

    def io_factory() -> CliIO:
        created = CliIO(stdout=io.StringIO(), stderr=io.StringIO())
        created_ios.append(created)
        return created

    def router_factory() -> CliRouter:
        created = _RecordingRouter(exit_code=0)
        created_routers.append(created)
        return created

    error_handler = _SpyErrorHandler()
    runner = CliRunner(
        mode=CliMode.HUMAN,
        router_factory=router_factory,
        io_factory=io_factory,
        error_handler=error_handler,
    )

    monkeypatch.setattr(sys, "argv", ["sdd", "status", "--all"])
    code_explicit = runner(["status"])
    code_from_sys = runner(None)

    assert code_explicit == 0
    assert code_from_sys == 0
    assert error_handler.calls == []
    assert len(created_ios) == 2
    assert created_ios[0] is not created_ios[1]
    assert len(created_routers) == 2
    assert created_routers[0] is not created_routers[1]
    assert created_routers[0].calls == [(CliMode.HUMAN, ["status"], created_ios[0])]
    assert created_routers[1].calls == [(CliMode.HUMAN, ["status", "--all"], created_ios[1])]


def test_cli_runner_forwards_bootstrap_and_dispatch_exceptions_to_error_handler() -> None:
    bootstrap_error = RuntimeError("erro no bootstrap")
    dispatch_error = RuntimeError("erro no despacho")

    def failing_router_factory() -> CliRouter:
        raise bootstrap_error

    human_spy = _SpyErrorHandler(exit_code=3)
    human_runner = CliRunner(
        mode=CliMode.HUMAN,
        router_factory=failing_router_factory,
        io_factory=CliIO,
        error_handler=human_spy,
        force_json_errors=False,
    )

    assert human_runner(["status"]) == 3
    assert human_runner(["status", "--json"]) == 3
    assert len(human_spy.calls) == 2
    assert human_spy.calls[0][0] is bootstrap_error
    assert human_spy.calls[0][1] == CliMode.HUMAN
    assert human_spy.calls[0][2] is False
    assert human_spy.calls[1][0] is bootstrap_error
    assert human_spy.calls[1][2] is True

    agent_spy = _SpyErrorHandler(exit_code=3)
    agent_runner = CliRunner(
        mode=CliMode.AGENT,
        router_factory=lambda: _RecordingRouter(error=dispatch_error),
        io_factory=CliIO,
        error_handler=agent_spy,
        force_json_errors=True,
    )

    assert agent_runner(["status"]) == 3
    assert len(agent_spy.calls) == 1
    assert agent_spy.calls[0][0] is dispatch_error
    assert agent_spy.calls[0][1] == CliMode.AGENT
    assert agent_spy.calls[0][2] is True


def test_cli_runner_factory_creates_default_runners_and_supports_custom_mode_specs() -> None:
    default_factory = CliRunnerFactory()
    assert isinstance(default_factory.create(CliMode.HUMAN), CliRunner)
    assert isinstance(default_factory.create(CliMode.AGENT), CliRunner)

    custom_io = CliIO(stdout=io.StringIO(), stderr=io.StringIO())
    recording_router = _RecordingRouter(exit_code=0)
    mutable_specs: dict[CliMode, CliModeSpec] = {
        CliMode.HUMAN: CliModeSpec(io_factory=lambda: custom_io, force_json_errors=True),
    }
    spy_handler = _SpyErrorHandler()
    custom_factory = CliRunnerFactory(
        mode_specs=mutable_specs,
        router_factory=lambda: recording_router,
        error_handler=spy_handler,
    )
    mutable_specs.clear()

    runner = custom_factory.create(CliMode.HUMAN)
    assert runner(["demo"]) == 0
    assert recording_router.calls == [(CliMode.HUMAN, ["demo"], custom_io)]
    assert spy_handler.calls == []


def test_cli_runner_factory_rejects_unregistered_mode_with_blocked_error() -> None:
    factory = CliRunnerFactory(
        mode_specs={CliMode.HUMAN: DEFAULT_MODE_SPECS[CliMode.HUMAN]},
    )

    with pytest.raises(BlockedActionError) as exc_info:
        factory.create(CliMode.AGENT)

    assert exc_info.value.code == ErrorCode.INVALID_ARGUMENT
    assert exc_info.value.status == ResultStatus.BLOCKED


def test_cli_runner_factory_fails_when_custom_context_omits_action_registry(
    tmp_path: Path,
) -> None:
    spy_handler = _SpyErrorHandler(exit_code=3)
    factory = CliRunnerFactory(
        context_factory=lambda: SharedContext(
            config=AppConfig(project_root=tmp_path),
            action_registry=None,
        ),
        error_handler=spy_handler,
    )

    runner = factory.create(CliMode.HUMAN)
    exit_code = runner(["status"])

    assert exit_code == 3
    assert len(spy_handler.calls) == 1
    captured_exc = spy_handler.calls[0][0]
    assert isinstance(captured_exc, InternalApplicationError)
    assert captured_exc.code == ErrorCode.INTERNAL_ERROR
    assert "ActionRegistry" in captured_exc.message


def test_main_human_text_mode_writes_error_to_stderr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)

    exit_code = main([])

    assert exit_code == 1
    assert stdout.getvalue() == ""
    assert "[BLOCKED] cli" in stderr.getvalue()
    assert ErrorCode.INVALID_ARGUMENT.value in stderr.getvalue()


def test_main_human_json_mode_and_sys_argv_fallback_emit_json_stdout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for argv_arg, sys_argv in [
        (["--json"], ["sdd"]),
        (None, ["sdd", "--json"]),
    ]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        monkeypatch.setattr(sys, "stdout", stdout)
        monkeypatch.setattr(sys, "stderr", stderr)
        monkeypatch.setattr(sys, "argv", sys_argv)

        exit_code = main(argv_arg)

        assert exit_code == 1
        assert stderr.getvalue() == ""
        payload = json.loads(stdout.getvalue())
        assert set(payload.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert payload["status"] == "blocked"
        assert payload["exit_code"] == 1
        assert payload["command"] == "cli"
        assert payload["error"]["code"] == ErrorCode.INVALID_ARGUMENT.value


def test_main_agent_emits_json_stdout_without_blocking_stdin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdin", NullStdin())
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)

    exit_code = main_agent(["acao_inexistente"])

    assert exit_code == 1
    assert stderr.getvalue() == ""
    payload = json.loads(stdout.getvalue())
    assert set(payload.keys()) == _EXPECTED_ENVELOPE_KEYS
    assert payload["status"] == "blocked"
    assert payload["exit_code"] == 1
    assert payload["command"] == "acao_inexistente"
    assert payload["error"]["code"] == ErrorCode.INVALID_ARGUMENT.value


def test_main_entrypoints_handle_unexpected_bootstrap_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken_create(**_kwargs: Any) -> SharedContext:
        raise RuntimeError("falha critica de bootstrap")

    monkeypatch.setattr(SharedContextFactory, "create", staticmethod(broken_create))
    monkeypatch.setattr(sys, "stdin", NullStdin())

    text_stdout = io.StringIO()
    text_stderr = io.StringIO()
    monkeypatch.setattr(sys, "stdout", text_stdout)
    monkeypatch.setattr(sys, "stderr", text_stderr)
    assert main(["status"]) == 3
    assert text_stdout.getvalue() == ""
    assert "Traceback" in text_stderr.getvalue()
    assert "[ERROR] bootstrap" in text_stderr.getvalue()

    for entrypoint, args in (
        (main, ["status", "--json"]),
        (main_agent, ["status"]),
    ):
        json_stdout = io.StringIO()
        json_stderr = io.StringIO()
        monkeypatch.setattr(sys, "stdout", json_stdout)
        monkeypatch.setattr(sys, "stderr", json_stderr)

        assert entrypoint(args) == 3
        assert "Traceback" in json_stderr.getvalue()
        payload = json.loads(json_stdout.getvalue())
        assert set(payload.keys()) == _EXPECTED_ENVELOPE_KEYS
        assert payload["status"] == "error"
        assert payload["exit_code"] == 3
        assert payload["command"] == "bootstrap"
        assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value
        assert payload["error"]["message"] == "falha critica de bootstrap"


def test_runner_protocols_and_thin_call_delegation() -> None:
    assert getattr(CliRunnerProtocol.__call__, "__isabstractmethod__", False) is True
    assert (
        getattr(CliBootstrapErrorHandlerProtocol.__call__, "__isabstractmethod__", False)
        is True
    )
    assert CliRunnerProtocol in CliRunner.__mro__
    assert CliBootstrapErrorHandlerProtocol in CliBootstrapErrorHandler.__mro__

    runner_dir = Path(runner_pkg.__file__ or "").parent
    disallowed_nodes = (
        ast.If,
        ast.For,
        ast.AsyncFor,
        ast.While,
        ast.Try,
        ast.TryStar,
        ast.Match,
    )
    checked_callables = 0
    for py_file in sorted(runner_dir.rglob("*.py")):
        if py_file.name == "ports.py":
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == "__call__":
                        checked_callables += 1
                        for sub in ast.walk(item):
                            assert not isinstance(sub, disallowed_nodes)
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
                            "para metodo privado semantico."
                        )

    assert checked_callables == 2


def test_runner_facades_and_layer_boundaries() -> None:
    expected_runner: dict[str, object] = {
        "CliBootstrapErrorHandler": CliBootstrapErrorHandler,
        "CliBootstrapErrorHandlerProtocol": CliBootstrapErrorHandlerProtocol,
        "CliModeSpec": CliModeSpec,
        "CliRunner": CliRunner,
        "CliRunnerFactory": CliRunnerFactory,
        "CliRunnerProtocol": CliRunnerProtocol,
        "DEFAULT_MODE_SPECS": DEFAULT_MODE_SPECS,
        "build_agent_io": build_agent_io,
        "build_human_io": build_human_io,
    }

    assert "SharedContextFactory" in app_pkg.__all__
    assert getattr(app_pkg, "SharedContextFactory", None) is SharedContextFactory

    for pkg in (runner_pkg, cli_pkg):
        assert set(expected_runner.keys()).issubset(set(pkg.__all__))
        for name, expected_obj in expected_runner.items():
            assert getattr(pkg, name, None) is expected_obj

    def _imported_modules(file_path: Path) -> set[str]:
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
        modules: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                modules.add(node.module)
        return modules

    bootstrap_path = Path(app_pkg.__file__ or "").parent / "bootstrap.py"
    bootstrap_imports = _imported_modules(bootstrap_path)
    assert not any(
        mod.startswith(("py_sdd_toolkit.cli", "py_sdd_toolkit.services"))
        for mod in bootstrap_imports
    )

    runner_dir = Path(runner_pkg.__file__ or "").parent
    for py_file in sorted(runner_dir.rglob("*.py")):
        imports = _imported_modules(py_file)
        assert not any(mod.startswith("py_sdd_toolkit.services") for mod in imports)
        if py_file.name == "models.py":
            assert "sys" not in imports

    main_path = Path(main_mod.__file__ or "")
    main_tree = ast.parse(main_path.read_text(encoding="utf-8"), filename=str(main_path))
    main_imports = _imported_modules(main_path)
    assert not any(
        mod == "sys" or mod.startswith(("py_sdd_toolkit.app", "py_sdd_toolkit.services"))
        for mod in main_imports
    )
    top_level_defs = {
        node.name
        for node in main_tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    assert top_level_defs == {"main", "main_agent"}
    assert not any(
        isinstance(node, (ast.Try, ast.TryStar, ast.ClassDef))
        for node in ast.walk(main_tree)
    )
