"""Writer de saída padrão para CliIO.stdout."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class StdoutWriter(StreamWriterProtocol):
    """Escreve o payload seguido de quebra de linha em io.stdout."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, payload: str, *, io: CliIO) -> None:
        self._write_line(payload, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _write_line(self, payload: str, io: CliIO) -> None:
        io.stdout.write(f"{payload}\n")
