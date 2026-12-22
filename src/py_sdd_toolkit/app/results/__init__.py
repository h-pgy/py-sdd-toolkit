"""Contratos de resultado da camada de aplicacao."""

from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.models import ActionActor, NextAction, WarningItem
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus

__all__ = [
    "ActionActor",
    "ExecutionResult",
    "ExecutionResultFactory",
    "NextAction",
    "ResultProtocol",
    "ResultStatus",
    "WarningItem",
]
