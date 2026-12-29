# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_10_contexto_e_container/TASK.md
"""Contrato abstrato de container de injeção de dependências por caso de uso."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, Generic, TypeVar

from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator

if TYPE_CHECKING:
    from py_sdd_toolkit.application.context import SharedContext

TOrchestrator = TypeVar("TOrchestrator", bound=BaseOrchestrator[Any, Any])


class BaseContainer(ABC, Generic[TOrchestrator]):
    """Contrato abstrato de container de dependências por caso de uso."""

    def __init__(self, context: SharedContext) -> None:
        self._context = context

    @abstractmethod
    def build(self) -> TOrchestrator:
        """Constrói e retorna uma instância tipada de BaseOrchestrator."""
