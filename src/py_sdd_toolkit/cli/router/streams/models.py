# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Container imutável de streams de entrada e saída da CLI."""

from dataclasses import dataclass, field

from py_sdd_toolkit.cli.router.streams.null_output import NullOutputStream
from py_sdd_toolkit.cli.router.streams.null_stdin import NullStdin
from py_sdd_toolkit.cli.router.streams.ports import OutputStreamPort, StdinPort


@dataclass(frozen=True)
class CliIO:
    """Agrupa streams explícitos de stdin, stdout e stderr isolados de sys.*."""

    stdin: StdinPort | None = field(default_factory=NullStdin)  # None: stdin fechado
    stdout: OutputStreamPort = field(default_factory=NullOutputStream)
    stderr: OutputStreamPort = field(default_factory=NullOutputStream)
