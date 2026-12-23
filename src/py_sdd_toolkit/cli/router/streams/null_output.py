"""Null Object seguro para descarte silencioso de saída."""

from py_sdd_toolkit.cli.router.streams.ports import OutputStreamPort


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class NullOutputStream(OutputStreamPort):
    """Implementação segura de OutputStreamPort que descarta dados sem I/O externo."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def write(self, data: str) -> int:
        return len(data)
