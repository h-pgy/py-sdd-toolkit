# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Writer no-op para descarte silencioso de saída."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


class NoOpOutputWriter(StreamWriterProtocol):
    """Descarta silenciosamente qualquer payload sem escrever nos streams de CliIO."""

    def __call__(self, payload: str, *, io: CliIO) -> None:
        self._discard(payload, io)

    def _discard(self, _payload: str, _io: CliIO) -> None:
        return None
