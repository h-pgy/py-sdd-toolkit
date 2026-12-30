# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
"""Fachada do subpacote application.base.use_case."""

from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.ports import LoggerPort
from py_sdd_toolkit.application.base.use_case.state_validator import StatePreconditionValidator

__all__ = [
    "BaseUseCase",
    "LoggerPort",
    "LoggerType",
    "NextActionValidator",
    "StatePreconditionValidator",
    "UseCaseErrorHandler",
    "UseCaseExecution",
    "UseCaseLoggerFactory",
]
