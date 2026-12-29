# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Writer de saída padrão para CliIO.stdout."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


class StdoutWriter(StreamWriterProtocol):
    """Escreve o payload seguido de quebra de linha em io.stdout."""

    def __call__(self, payload: str, *, io: CliIO) -> None:
        self._write_line(payload, io)

    def _write_line(self, payload: str, io: CliIO) -> None:
        io.stdout.write(f"{payload}\n")
