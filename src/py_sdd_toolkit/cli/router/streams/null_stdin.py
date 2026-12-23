"""Null Object seguro para entrada padrão não bloqueante."""

from py_sdd_toolkit.cli.router.streams.ports import StdinPort


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class NullStdin(StdinPort):
    """Implementação segura de StdinPort que nunca bloqueia e simula TTY vazio."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def read(self, size: int = -1) -> str:
        return ""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def isatty(self) -> bool:
        return True
