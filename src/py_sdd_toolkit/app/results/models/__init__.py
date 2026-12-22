"""Modelos auxiliares imutaveis da camada de resultados."""

from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem

# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
__all__ = [
    "ActionActor",
    "NextAction",
    "WarningItem",
]
