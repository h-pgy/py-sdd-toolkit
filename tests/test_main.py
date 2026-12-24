import ast
import io
import json
import sys
from pathlib import Path
from typing import Any

import pytest

import py_sdd_toolkit.main as main_mod
from py_sdd_toolkit.app.bootstrap import SharedContextFactory
from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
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


def test_main_entrypoint_structure_and_layer_boundaries() -> None:
    main_path = Path(main_mod.__file__ or "")
    main_tree = ast.parse(main_path.read_text(encoding="utf-8"), filename=str(main_path))
    main_imports: set[str] = set()
    for node in ast.walk(main_tree):
        if isinstance(node, ast.Import):
            main_imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            main_imports.add(node.module)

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
