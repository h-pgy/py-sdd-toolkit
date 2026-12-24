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
        builders: dict[LoggerType, Callable[[logging.Logger], logging.Logger]] = {
            LoggerType.STDERR: cls._configure_stderr,
            LoggerType.NULL: cls._configure_null,
            LoggerType.PROPAGATE: cls._configure_propagate,
        }
        builder = builders.get(logger_type)
        if builder is None:
            raise InternalApplicationError(f"Tipo de logger não suportado: '{logger_type}'.")
        logger = logging.getLogger(name)
        logger.handlers.clear()
        return builder(logger)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @staticmethod
    def _configure_stderr(logger: logging.Logger) -> logging.Logger:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
        logger.propagate = True
        return logger

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @staticmethod
    def _configure_null(logger: logging.Logger) -> logging.Logger:
        logger.addHandler(logging.NullHandler())
        logger.propagate = False
        return logger

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @staticmethod
    def _configure_propagate(logger: logging.Logger) -> logging.Logger:
        logger.propagate = True
        return logger
