# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Fachada pública de streams e estratégias de I/O do roteador CLI."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.noop_writer import NoOpOutputWriter
from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.ports import (
    OutputStreamPort,
    StdinPort,
    StreamWriterProtocol,
)
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter

__all__ = [
    "CliIO",
    "NoOpOutputWriter",
    "NullOutputStream",
    "NullStdin",
    "OutputStreamPort",
    "StderrWriter",
    "StdinPort",
    "StdoutWriter",
    "StreamWriterProtocol",
]
