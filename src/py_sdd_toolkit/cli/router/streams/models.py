"""Container imutável de streams de entrada e saída da CLI."""

from dataclasses import dataclass, field

from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.ports import OutputStreamPort, StdinPort


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
@dataclass(frozen=True)
class CliIO:
    """Agrupa streams explícitos de stdin, stdout e stderr isolados de sys.*."""

    stdin: StdinPort = field(default_factory=NullStdin)
    stdout: OutputStreamPort = field(default_factory=NullOutputStream)
    stderr: OutputStreamPort = field(default_factory=NullOutputStream)
