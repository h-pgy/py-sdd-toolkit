"""Fábrica dedicada de loggers para instâncias de BaseUseCase."""

import logging
import sys
from collections.abc import Callable
from enum import StrEnum

from py_sdd_toolkit.app.error_handling.exceptions import InternalApplicationError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class LoggerType(StrEnum):
    """Modos suportados de configuração de logger para casos de uso."""

    STDERR = "stderr"
    NULL = "null"
    PROPAGATE = "propagate"


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class UseCaseLoggerFactory:
    """Fábrica de logging.Logger por nome e modo de operação."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @classmethod
    def create(
        cls,
        name: str,
        logger_type: LoggerType = LoggerType.STDERR,
    ) -> logging.Logger:
        builders: dict[LoggerType, Callable[[logging.Logger, LoggerType], logging.Logger]] = {
            LoggerType.STDERR: cls._configure_stderr,
            LoggerType.NULL: cls._configure_null,
            LoggerType.PROPAGATE: cls._configure_propagate,
        }
        builder = builders.get(logger_type)
        if builder is None:
            raise InternalApplicationError(f"Tipo de logger não suportado: '{logger_type}'.")
        logger = logging.getLogger(name)
        logger.handlers.clear()
        return builder(logger, logger_type)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @staticmethod
    def _assert_logger_type(actual: LoggerType, expected: LoggerType) -> None:
        if actual is not expected:
            raise InternalApplicationError(
                f"Tipo de logger incompatível: esperado '{expected}', recebido '{actual}'."
            )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @classmethod
    def _configure_stderr(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.STDERR)
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
        logger.propagate = True
        return logger

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @classmethod
    def _configure_null(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.NULL)
        logger.addHandler(logging.NullHandler())
        logger.propagate = False
        return logger

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @classmethod
    def _configure_propagate(
        cls,
        logger: logging.Logger,
        logger_type: LoggerType,
    ) -> logging.Logger:
        cls._assert_logger_type(logger_type, LoggerType.PROPAGATE)
        logger.propagate = True
        return logger
