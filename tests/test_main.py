import ast
import io
import json
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import pytest

import py_sdd_toolkit.main as main_mod
from conftest import CliRun, Outcome, RunCli
from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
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

class _UntouchableStdin(io.StringIO):
    """Falha se alguém o consultar."""

    def read(self, size: int | None = -1, /) -> str:
        raise AssertionError("stdin.read() não deveria ter sido chamado.")

    def isatty(self) -> bool:
        raise AssertionError("stdin.isatty() não deveria ter sido chamado.")


_Entrypoint = Callable[[Sequence[str]], int]

_NEUTRAL_STATE = {
    "name": "NEUTRAL",
    "is_neutral": True,
    "spec_state": None,
    "task_state": None,
}
_DEMO_STATE = {**_NEUTRAL_STATE, "name": "DEMO", "is_neutral": False}


def _demo_envelope(**fields: Any) -> dict[str, Any]:
    """Envelope completo de um sucesso de `demo`, com os campos informados trocados."""
    return {
        "schema_version": "1.0",
        "status": "ok",
        "exit_code": 0,
        "command": "demo",
        "context": {"branch": None, "epic": None, "spec_dir": None, "task_dir": None},
        "state": _DEMO_STATE,
        "data": None,
        "warnings": [],
        "error": None,
        "next_action": None,
        **fields,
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
    monkeypatch.setattr(sys, "stdin", io.StringIO())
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

    monkeypatch.setattr(
        "py_sdd_toolkit.cli.runner.factory.build_shared_context", broken_create
    )
    monkeypatch.setattr(sys, "stdin", io.StringIO())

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
        mod == "sys" or mod.startswith(("py_sdd_toolkit.application", "py_sdd_toolkit.services"))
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


def test_text_success_is_written_to_stdout(run_cli: RunCli) -> None:
    result = run_cli(main, ["demo"])

    assert result == CliRun(
        exit_code=0,
        stdout='[OK] demo\nDados: {"name": "padrao"}\n',
        stderr="",
    )


@pytest.mark.parametrize(
    ("entrypoint", "argv", "name"),
    [
        pytest.param(main, ["demo", "--json"], "padrao", id="sdd"),
        pytest.param(main_agent, ["demo", "--input", '{"name": "ana"}'], "ana", id="sdd_agent"),
    ],
)
def test_json_success_writes_full_envelope(
    run_cli: RunCli, entrypoint: _Entrypoint, argv: list[str], name: str
) -> None:
    result = run_cli(entrypoint, argv)

    assert (result.exit_code, result.stderr) == (0, "")
    assert json.loads(result.stdout) == _demo_envelope(data={"name": name})


@pytest.mark.parametrize(
    ("argv", "stdin", "name"),
    [
        pytest.param(["demo"], '{"name": "pipe"}', "pipe", id="pipe"),
        pytest.param(
            ["demo", "--input", '{"name": "input"}'],
            '{"name": "pipe"}',
            "input",
            id="input_vence_pipe",
        ),
        pytest.param(["demo"], "", "padrao", id="sem_entrada"),
    ],
)
def test_agent_input_follows_precedence(
    run_cli: RunCli, argv: list[str], stdin: str, name: str
) -> None:
    result = run_cli(main_agent, argv, stdin=stdin)

    assert json.loads(result.stdout)["data"] == {"name": name}


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["schema", "demo"], id="prefixo"),
        pytest.param(["demo", "--schema"], id="flag"),
    ],
)
def test_agent_schema_forms_return_same_response(run_cli: RunCli, argv: list[str]) -> None:
    result = run_cli(main_agent, argv)

    json_schema = {
        "title": "DemoInput",
        "type": "object",
        "properties": {"name": {"title": "Name", "type": "string", "default": "padrao"}},
    }
    assert (result.exit_code, result.stderr) == (0, "")
    assert json.loads(result.stdout) == _demo_envelope(
        state=_NEUTRAL_STATE,
        data={"action": "demo", "json_schema": json_schema},
    )


def test_agent_invalid_json_input_is_blocked(run_cli: RunCli) -> None:
    result = run_cli(main_agent, ["demo", "--input", '{"name": '])

    assert (result.exit_code, result.stderr) == (1, "")
    payload = json.loads(result.stdout)
    assert (payload["status"], payload["command"]) == ("blocked", "demo")
    assert payload["error"]["code"] == ErrorCode.INVALID_ARGUMENT.value


@pytest.mark.parametrize(
    ("outcome", "exit_code", "stderr"),
    [
        pytest.param(
            "blocked",
            1,
            "[BLOCKED] demo\nErro [GATE_PRECONDITION_FAILED]: bloqueado\n",
            id="bloqueio",
        ),
        pytest.param(
            "corrupted",
            2,
            "[CORRUPTED] demo\nErro [INVARIANT_VIOLATION]: corrompido\n",
            id="estado_corrompido",
        ),
    ],
)
def test_text_application_error_is_written_to_stderr(
    run_cli: RunCli, outcome: Outcome, exit_code: int, stderr: str
) -> None:
    result = run_cli(main, ["demo"], outcome=outcome)

    assert result == CliRun(exit_code=exit_code, stdout="", stderr=stderr)


@pytest.mark.parametrize(
    ("entrypoint", "argv"),
    [
        pytest.param(main, ["demo", "--json"], id="sdd"),
        pytest.param(main_agent, ["demo"], id="sdd_agent"),
    ],
)
@pytest.mark.parametrize(
    ("outcome", "exit_code", "code", "message", "state"),
    [
        pytest.param(
            "blocked", 1, "GATE_PRECONDITION_FAILED", "bloqueado", _DEMO_STATE, id="bloqueio"
        ),
        pytest.param(
            "corrupted",
            2,
            "INVARIANT_VIOLATION",
            "corrompido",
            _NEUTRAL_STATE,
            id="estado_corrompido",
        ),
    ],
)
def test_json_application_error_writes_full_envelope_to_stdout(
    run_cli: RunCli,
    entrypoint: _Entrypoint,
    argv: list[str],
    outcome: Outcome,
    exit_code: int,
    code: str,
    message: str,
    state: dict[str, Any],
) -> None:
    result = run_cli(entrypoint, argv, outcome=outcome)

    assert (result.exit_code, result.stderr) == (exit_code, "")
    assert json.loads(result.stdout) == _demo_envelope(
        status=outcome,
        exit_code=exit_code,
        state=state,
        error={"code": code, "message": message, "violations": [], "log_path": None},
    )


def test_text_unexpected_error_is_written_to_stderr_with_traceback(run_cli: RunCli) -> None:
    result = run_cli(main, ["demo"], outcome="crash")

    assert (result.exit_code, result.stdout) == (3, "")
    assert "Traceback (most recent call last):" in result.stderr
    assert "[ERROR] demo\nErro [INTERNAL_ERROR]: falha inesperada\n" in result.stderr


@pytest.mark.parametrize(
    ("entrypoint", "argv"),
    [
        pytest.param(main, ["demo", "--json"], id="sdd"),
        pytest.param(main_agent, ["demo"], id="sdd_agent"),
    ],
)
def test_json_unexpected_error_writes_single_envelope_and_traceback(
    run_cli: RunCli, entrypoint: _Entrypoint, argv: list[str]
) -> None:
    result = run_cli(entrypoint, argv, outcome="crash")

    assert result.exit_code == 3
    assert "Traceback (most recent call last):" in result.stderr
    payload = json.loads(result.stdout)
    assert set(payload) == _EXPECTED_ENVELOPE_KEYS
    assert (payload["status"], payload["exit_code"]) == ("error", 3)
    assert payload["command"] == "demo"
    assert payload["error"]["code"] == ErrorCode.INTERNAL_ERROR.value


@pytest.mark.parametrize(
    ("entrypoint", "argv"),
    [
        pytest.param(main, ["demo", "--json"], id="sdd"),
        pytest.param(main_agent, ["demo"], id="sdd_agent"),
    ],
)
def test_json_unexpected_error_in_use_case_uses_default_context_and_state(
    run_cli: RunCli, entrypoint: _Entrypoint, argv: list[str]
) -> None:
    result = run_cli(entrypoint, argv, outcome="crash")

    assert result.exit_code == 3
    assert result.stderr.count("Traceback (most recent call last):") == 1
    assert json.loads(result.stdout) == _demo_envelope(
        status="error",
        exit_code=3,
        state=_NEUTRAL_STATE,
        error={
            "code": "INTERNAL_ERROR",
            "message": "falha inesperada",
            "violations": [],
            "log_path": None,
        },
    )


def test_text_unexpected_error_outside_use_case_names_the_command(run_cli: RunCli) -> None:
    result = run_cli(main, ["demo"], composition_error=RuntimeError("falha de montagem"))

    assert (result.exit_code, result.stdout) == (3, "")
    assert result.stderr.count("Traceback (most recent call last):") == 1
    assert result.stderr.endswith(
        "[ERROR] demo\nErro [INTERNAL_ERROR]: falha de montagem\n"
    )


@pytest.mark.parametrize(
    ("entrypoint", "argv"),
    [
        pytest.param(main, ["demo", "--json"], id="sdd"),
        pytest.param(main_agent, ["demo"], id="sdd_agent"),
    ],
)
def test_json_unexpected_error_outside_use_case_names_the_command(
    run_cli: RunCli, entrypoint: _Entrypoint, argv: list[str]
) -> None:
    result = run_cli(entrypoint, argv, composition_error=RuntimeError("falha de montagem"))

    assert result.exit_code == 3
    assert result.stderr.count("Traceback (most recent call last):") == 1
    assert json.loads(result.stdout) == _demo_envelope(
        status="error",
        exit_code=3,
        state=_NEUTRAL_STATE,
        error={
            "code": "INTERNAL_ERROR",
            "message": "falha de montagem",
            "violations": [],
            "log_path": None,
        },
    )


def test_text_application_error_building_context_keeps_code_and_status(
    run_cli: RunCli,
) -> None:
    error = BlockedActionError(code=ErrorCode.CONFIG_MISSING, message="sem config")

    result = run_cli(main, ["demo"], context_error=error)

    assert result == CliRun(
        exit_code=1,
        stdout="",
        stderr="[BLOCKED] bootstrap\nErro [CONFIG_MISSING]: sem config\n",
    )


@pytest.mark.parametrize(
    ("entrypoint", "argv"),
    [
        pytest.param(main, ["demo", "--json"], id="sdd"),
        pytest.param(main_agent, ["demo"], id="sdd_agent"),
    ],
)
def test_json_application_error_building_context_keeps_code_and_status(
    run_cli: RunCli, entrypoint: _Entrypoint, argv: list[str]
) -> None:
    error = BlockedActionError(code=ErrorCode.CONFIG_MISSING, message="sem config")

    result = run_cli(entrypoint, argv, context_error=error)

    assert (result.exit_code, result.stderr) == (1, "")
    assert json.loads(result.stdout) == _demo_envelope(
        status="blocked",
        exit_code=1,
        command="bootstrap",
        state=_NEUTRAL_STATE,
        error={
            "code": "CONFIG_MISSING",
            "message": "sem config",
            "violations": [],
            "log_path": None,
        },
    )


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param([], id="sem_argumentos"),
        pytest.param(["--input", "{}"], id="opcao_no_lugar_do_comando"),
    ],
)
def test_agent_without_valid_command_answers_as_agent(run_cli: RunCli, argv: list[str]) -> None:
    result = run_cli(main_agent, argv)

    assert (result.exit_code, result.stderr) == (1, "")
    payload = json.loads(result.stdout)
    assert (payload["command"], payload["error"]["code"]) == ("agent", "INVALID_ARGUMENT")


def test_agent_with_closed_stdin_runs_with_empty_input(run_cli: RunCli) -> None:
    result = run_cli(main_agent, ["demo"], stdin=None)

    assert (result.exit_code, result.stderr) == (0, "")
    assert json.loads(result.stdout) == _demo_envelope(data={"name": "padrao"})


@pytest.mark.parametrize("errors", ["strict", "surrogateescape"])
def test_agent_blocks_invalid_bytes_in_stdin(run_cli: RunCli, errors: str) -> None:
    # Fora o byte 0xff, o JSON e valido: so a leitura pode barrar a acao.
    stdin = io.TextIOWrapper(
        io.BytesIO(b'{"name": "\xff"}'), encoding="utf-8", errors=errors
    )

    result = run_cli(main_agent, ["demo"], stdin=stdin)

    assert (result.exit_code, result.stderr) == (1, "")
    payload = json.loads(result.stdout)
    assert (payload["status"], payload["command"]) == ("blocked", "demo")
    assert payload["error"]["code"] == ErrorCode.INVALID_ARGUMENT.value


@pytest.mark.parametrize(
    ("argv", "output", "silent", "header"),
    [
        pytest.param(["demo", "--x", "y"], "stderr", "stdout", "[BLOCKED] demo", id="texto"),
        pytest.param(
            ["demo", "--x", "--json", "y"], "stdout", "stderr", '"command": "demo"', id="json"
        ),
    ],
)
def test_human_blocks_arguments_of_action_without_binding(
    run_cli: RunCli, argv: list[str], output: str, silent: str, header: str
) -> None:
    result = run_cli(main, argv)

    assert (result.exit_code, getattr(result, silent)) == (1, "")
    text = getattr(result, output)
    assert header in text
    assert ErrorCode.INVALID_ARGUMENT.value in text
    assert "--x y" in text


def test_agent_schema_answers_with_closed_stdin(run_cli: RunCli) -> None:
    result = run_cli(main_agent, ["schema", "demo"], stdin=None)

    assert (result.exit_code, result.stderr) == (0, "")
    assert json.loads(result.stdout)["data"]["action"] == "demo"


def test_unknown_action_with_arguments_is_reported_as_unregistered(run_cli: RunCli) -> None:
    result = run_cli(main, ["nao_existe", "--x", "y"])

    assert (result.exit_code, result.stdout) == (1, "")
    assert "Ação não registrada: 'nao_existe'" in result.stderr


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["nao_existe"], id="acao"),
        pytest.param(["schema", "nao_existe"], id="schema"),
    ],
)
def test_agent_reports_unknown_action_without_reading_stdin(
    run_cli: RunCli, argv: list[str]
) -> None:
    result = run_cli(main_agent, argv, stdin=_UntouchableStdin())

    assert (result.exit_code, result.stderr) == (1, "")
    payload = json.loads(result.stdout)
    assert (payload["status"], payload["command"]) == ("blocked", "nao_existe")
    assert payload["error"]["code"] == ErrorCode.INVALID_ARGUMENT.value
    assert payload["error"]["message"] == "Ação não registrada: 'nao_existe'."


def test_agent_schema_request_answers_without_reading_stdin_or_building_use_case(
    run_cli: RunCli,
) -> None:
    result = run_cli(
        main_agent,
        ["schema", "demo"],
        stdin=_UntouchableStdin(),
        composition_error=RuntimeError("o caso de uso não deveria ter sido montado"),
    )

    assert (result.exit_code, result.stderr) == (0, "")
    assert json.loads(result.stdout)["data"]["action"] == "demo"


def test_agent_blocks_unknown_input_key(run_cli: RunCli) -> None:
    result = run_cli(main_agent, ["demo", "--input", '{"nome": "ana"}'])

    assert (result.exit_code, result.stderr) == (1, "")
    assert json.loads(result.stdout) == _demo_envelope(
        status="blocked",
        exit_code=1,
        state=_NEUTRAL_STATE,
        error={
            "code": "INVALID_ARGUMENT",
            "message": "Argumentos inválidos para ação 'demo'.",
            "violations": [
                {
                    "rule": "extra_forbidden",
                    "target": "nome",
                    "detail": "Extra inputs are not permitted",
                }
            ],
            "log_path": None,
        },
    )


def test_agent_blocks_envelope_received_by_pipe(run_cli: RunCli) -> None:
    previous = run_cli(main_agent, ["demo"])

    result = run_cli(main_agent, ["demo"], stdin=previous.stdout)

    assert (result.exit_code, result.stderr) == (1, "")
    payload = json.loads(result.stdout)
    assert (payload["data"], payload["error"]["code"]) == (None, "INVALID_ARGUMENT")
    assert {item["target"] for item in payload["error"]["violations"]} == _EXPECTED_ENVELOPE_KEYS
