import io
from typing import Any

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation, ExecutionError
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.protocol import ResultProtocol
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.emitters.error_mapper import map_application_error
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter


class _SpyFormatter:
    def __init__(self, prefix: str) -> None:
        self._prefix = prefix
        self.calls: list[ResultProtocol[Any]] = []

    def __call__(self, result: ResultProtocol[Any]) -> str:
        self.calls.append(result)
        return f"{self._prefix}:{result.status.value}:{result.action}"


def _build_memory_io() -> tuple[CliIO, io.StringIO, io.StringIO]:
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    cli_io = CliIO(
        stdin=NullStdin(),
        stdout=stdout_buf,
        stderr=stderr_buf,
    )
    return cli_io, stdout_buf, stderr_buf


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
