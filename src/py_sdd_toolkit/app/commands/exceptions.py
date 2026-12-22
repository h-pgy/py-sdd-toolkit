from py_sdd_toolkit.app.error_handling.exceptions import InternalApplicationError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/07_comandos_atomicos/TASK.md
class IrreversibleCommandError(InternalApplicationError):
    """Erro lancado ao tentar reverter um comando irreversivel."""

    def __init__(self, command_name: str) -> None:
        super().__init__(f"Comando irreversível não suporta rollback: {command_name}.")
