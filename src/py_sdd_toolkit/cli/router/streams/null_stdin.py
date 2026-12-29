# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Null Object seguro para entrada padrão não bloqueante."""

from py_sdd_toolkit.cli.router.streams.ports import StdinPort


class NullStdin(StdinPort):
    """Implementação segura de StdinPort que nunca bloqueia e simula TTY vazio."""

    def read(self, size: int = -1) -> str:
        return ""

    def isatty(self) -> bool:
        return True
