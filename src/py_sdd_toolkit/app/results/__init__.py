"""Contratos de resultado da camada de aplicacao."""

from py_sdd_toolkit.app.results.models import ActionActor, NextAction, WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus

__all__ = [
    "ActionActor",
    "NextAction",
    "ResultStatus",
    "WarningItem",
]
