"""Fachada do subpacote app.base.use_case (stub minimo da fase Red)."""

from py_sdd_toolkit.app.base.use_case.base import BaseUseCase
from py_sdd_toolkit.app.base.use_case.command_executor import CommandExecutor
from py_sdd_toolkit.app.base.use_case.error_handler import UseCaseErrorHandler
from py_sdd_toolkit.app.base.use_case.logger import LoggerType, UseCaseLoggerFactory
from py_sdd_toolkit.app.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.app.base.use_case.ports import (
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.app.base.use_case.state_validator import StatePreconditionValidator

__all__: list[str] = []
