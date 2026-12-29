# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_07_comandos_atomicos/TASK.md
from py_sdd_toolkit.application.error_handling.exceptions import InternalApplicationError


class IrreversibleCommandError(InternalApplicationError):
    """Erro lancado ao tentar reverter um comando irreversivel."""

    def __init__(self, command_name: str) -> None:
        super().__init__(f"Comando irreversível não suporta rollback: {command_name}.")
