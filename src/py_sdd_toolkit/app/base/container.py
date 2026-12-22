"""Contrato abstrato de container de injeção de dependências por caso de uso."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Generic, TypeVar

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator

if TYPE_CHECKING:
    from py_sdd_toolkit.app.context import SharedContext

TOrchestrator = TypeVar("TOrchestrator", bound=BaseOrchestrator[Any, Any])


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
class BaseContainer(ABC, Generic[TOrchestrator]):
    """Contrato abstrato de container de dependências por caso de uso."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
    def __init__(self, context: SharedContext) -> None:
        self._context = context

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
    @abstractmethod
    def build(self) -> TOrchestrator:
        """Constrói e retorna uma instância tipada de BaseOrchestrator."""
