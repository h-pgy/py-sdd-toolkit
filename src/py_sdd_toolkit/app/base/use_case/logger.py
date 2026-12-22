"""Fabrica dedicada de loggers para instancias de BaseUseCase."""

from enum import StrEnum
import logging


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class LoggerType(StrEnum):
    """Modos suportados de configuracao de logger para casos de uso."""

    STDERR = "stderr"
    NULL = "null"
    PROPAGATE = "propagate"


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class UseCaseLoggerFactory:
    """Fabrica de logging.Logger por nome e modo de operacao."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    @classmethod
    def create(
        cls,
        name: str,
        logger_type: LoggerType = LoggerType.STDERR,
    ) -> logging.Logger:
        raise NotImplementedError
