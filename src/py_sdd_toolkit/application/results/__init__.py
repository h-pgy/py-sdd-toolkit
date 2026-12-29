"""Contratos de resultado da camada de aplicacao."""

from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.factory import ExecutionResultFactory
from py_sdd_toolkit.application.results.models import ActionActor, NextAction, WarningItem
from py_sdd_toolkit.application.results.protocol import ResultProtocol
from py_sdd_toolkit.application.results.status import ResultStatus

__all__ = [
    "ActionActor",
    "ExecutionResult",
    "ExecutionResultFactory",
    "NextAction",
    "ResultProtocol",
    "ResultStatus",
    "WarningItem",
]
