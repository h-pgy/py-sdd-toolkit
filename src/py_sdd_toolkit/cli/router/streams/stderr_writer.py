"""Writer de saída de erro para CliIO.stderr."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class StderrWriter(StreamWriterProtocol):
    """Escreve o payload seguido de quebra de linha em io.stderr."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, payload: str, *, io: CliIO) -> None:
        self._write_line(payload, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _write_line(self, payload: str, io: CliIO) -> None:
        io.stderr.write(f"{payload}\n")
