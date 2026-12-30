# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Fachada do subpacote application.base."""

from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case import (
    BaseUseCase,
    NextActionValidator,
    StatePreconditionValidator,
    UseCaseExecution,
)

__all__ = [
    "BaseComposer",
    "BaseUseCase",
    "NextActionValidator",
    "StatePreconditionValidator",
    "UseCaseExecution",
]
