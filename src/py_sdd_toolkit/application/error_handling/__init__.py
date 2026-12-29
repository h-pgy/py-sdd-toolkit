"""Gestor central de erros da camada de aplicacao."""

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    CorruptedStateError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.error_handling.models import ErrorViolation, ExecutionError

__all__ = [
    "ApplicationError",
    "BlockedActionError",
    "CorruptedStateError",
    "ErrorCode",
    "ErrorViolation",
    "ExecutionError",
    "InternalApplicationError",
]
