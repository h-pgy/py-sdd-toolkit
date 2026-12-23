"""Writer no-op para descarte silencioso de saída."""

from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class NoOpOutputWriter(StreamWriterProtocol):
    """Stub mínimo de NoOpOutputWriter para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, payload: str, *, io: CliIO) -> None:
        raise NotImplementedError
