import io
from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from py_sdd_toolkit.cli.router.streams.agent_stdin import AgentStdinResolver
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.noop_writer import NoOpOutputWriter
from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.passthrough_stdin import PassthroughStdinResolver
from py_sdd_toolkit.cli.router.streams.ports import StdinPort
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter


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


def _build_memory_io(*, stdin: StdinPort | None = None) -> tuple[CliIO, io.StringIO, io.StringIO]:
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    cli_io = CliIO(
        stdin=stdin if stdin is not None else NullStdin(),
        stdout=stdout_buf,
        stderr=stderr_buf,
    )
    return cli_io, stdout_buf, stderr_buf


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
