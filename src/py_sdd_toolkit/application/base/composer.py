# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Contrato base de composição de um caso de uso."""

from abc import ABC, abstractmethod
from typing import Any, ClassVar, Generic, TypeVar

from py_sdd_toolkit.application.base.use_case import BaseUseCase
from py_sdd_toolkit.application.context import SharedContext

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseComposer(ABC, Generic[TInput, TOutput]):
    """Monta um caso de uso a partir do contexto compartilhado.

    Cada composer concreto declara em `use_case` a classe que `build()` devolve.
    """

    use_case: ClassVar[type[BaseUseCase[Any, Any]]]

    def __init__(self, context: SharedContext) -> None:
        raise NotImplementedError

    @abstractmethod
    def build(self) -> BaseUseCase[TInput, TOutput]:
        """Devolve o caso de uso concreto, que herda de BaseUseCase, pronto para run()."""
