"""Writer no-op para descarte silencioso de saída."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class NoOpOutputWriter(StreamWriterProtocol):
    """Descarta silenciosamente qualquer payload sem escrever nos streams de CliIO."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, payload: str, *, io: CliIO) -> None:
        self._discard(payload, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _discard(self, _payload: str, _io: CliIO) -> None:
        return None
