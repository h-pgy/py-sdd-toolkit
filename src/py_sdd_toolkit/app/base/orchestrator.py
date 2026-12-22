"""Fabrica base de instancias limpas de BaseUseCase por execucao."""

from typing import Generic, TypeVar

from py_sdd_toolkit.app.base.use_case import BaseUseCase
from py_sdd_toolkit.app.results.execution import ExecutionResult

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class BaseOrchestrator(Generic[TInput, TOutput]):
    """Stub minimo do orquestrador base (fabrica de BaseUseCase)."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(self) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def create_use_case(self) -> BaseUseCase[TInput, TOutput]:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def execute(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        raise NotImplementedError
