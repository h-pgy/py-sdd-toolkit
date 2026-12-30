# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Contratos de resultado da camada de aplicacao."""

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models import ActionActor, NextAction, WarningItem

__all__ = [
    "ActionActor",
    "ExecutionResult",
    "NextAction",
    "ResultStatus",
    "WarningItem",
]
