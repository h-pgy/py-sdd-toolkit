# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_05_modelos_resultado/TASK.md
"""Modelos auxiliares imutaveis da camada de resultados."""

from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem

__all__ = [
    "ActionActor",
    "NextAction",
    "WarningItem",
]
