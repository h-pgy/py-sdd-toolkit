# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Null Object seguro para descarte silencioso de saída."""

from py_sdd_toolkit.cli.router.streams.ports import OutputStreamPort


class NullOutputStream(OutputStreamPort):
    """Implementação segura de OutputStreamPort que descarta dados sem I/O externo."""

    def write(self, data: str) -> int:
        return len(data)
