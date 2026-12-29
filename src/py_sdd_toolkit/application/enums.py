# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_18_refactor_arquitetura_e_simplicidade/TASK.md
"""Enums primitivos compartilhados da camada de aplicacao."""

from enum import StrEnum


class ResultStatus(StrEnum):
    """Status semantico de execucao da camada de aplicacao."""

    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"


class ActionActor(StrEnum):
    """Ator responsavel por executar a proxima acao sugerida."""

    AGENT = "agent"
    HUMAN = "human"


__all__ = [
    "ActionActor",
    "ResultStatus",
]
