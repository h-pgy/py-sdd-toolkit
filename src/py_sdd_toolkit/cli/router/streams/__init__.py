"""Fachada pública de streams e estratégias de I/O do roteador CLI."""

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

__all__ = [
    "AgentStdinResolver",
    "CliIO",
    "NoOpOutputWriter",
    "NullOutputStream",
    "NullStdin",
    "OutputStreamPort",
    "PassthroughStdinResolver",
    "StderrWriter",
    "StdinPort",
    "StdinResolverProtocol",
    "StdoutWriter",
    "StreamWriterProtocol",
]
