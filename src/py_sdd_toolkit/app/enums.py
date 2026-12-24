"""Enums primitivos compartilhados da camada de aplicacao."""

from enum import StrEnum


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/18_refactor_arquitetura_e_simplicidade/TASK.md  # noqa: E501
class ResultStatus(StrEnum):
    """Status semantico de execucao da camada de aplicacao."""

    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/18_refactor_arquitetura_e_simplicidade/TASK.md  # noqa: E501
class ActionActor(StrEnum):
    """Ator responsavel por executar a proxima acao sugerida."""

    AGENT = "agent"
    HUMAN = "human"


__all__ = [
    "ActionActor",
    "ResultStatus",
]
