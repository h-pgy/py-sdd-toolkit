# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
"""Fábrica base de instâncias limpas de BaseUseCase por execução."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.application.base.use_case import BaseUseCase
from py_sdd_toolkit.application.results.execution import ExecutionResult

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseOrchestrator(ABC, Generic[TInput, TOutput]):
    """Fábrica de instâncias limpas de BaseUseCase por execução.

    Cada caso de uso concreto define sua própria subclasse de BaseOrchestrator,
    recebendo dependências no __init__ (via BaseContainer ou doubles de teste)
    para instanciar um BaseUseCase novo e sem estado residual a cada chamada.
    """

    @abstractmethod
    def create_use_case(self) -> BaseUseCase[TInput, TOutput]:
        """Instancia um novo BaseUseCase usando as dependências injetadas no orquestrador.

        Não recebe parâmetros porque as dependências do caso de uso já são mantidas
        na própria subclasse concreta do orquestrador, isolando quem chama execute()
        dos detalhes internos de montagem do UseCase.
        """

    def execute(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        use_case = self.create_use_case()
        return use_case.run(input_dto)
