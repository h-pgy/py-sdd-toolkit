from enum import StrEnum


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ResultStatus(StrEnum):
    """Status semantico de execucao da camada de aplicacao."""

    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"
