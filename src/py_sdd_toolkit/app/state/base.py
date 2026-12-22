"""Hierarquia abstrata de estados da maquina de estados."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
class AbstractState(ABC):
    """Contrato abstrato base para estados avaliados na camada de aplicacao."""

    name: ClassVar[str]
    is_neutral: ClassVar[bool] = False

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
    @abstractmethod
    def to_snapshot(self) -> StateSnapshot:
        """Gera o StateSnapshot imutavel correspondente a este estado."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    def __eq__(self, other: object) -> bool:
        """Compara estados por valor (tipo concreto, nome e flag neutra)."""
        if not isinstance(other, AbstractState):
            return NotImplemented
        return (
            type(self) is type(other)
            and self.name == other.name
            and self.is_neutral == other.is_neutral
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    def __hash__(self) -> int:
        """Retorna hash consistente com a igualdade por valor do estado."""
        return hash((type(self), self.name, self.is_neutral))


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
class AbstractSpecState(AbstractState, ABC):
    """Base abstrata tipada para estados de nivel de Spec."""


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
class AbstractTaskState(AbstractState, ABC):
    """Base abstrata tipada para estados de nivel de Task."""


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
class NeutralState(AbstractState):
    """Estado utilitario neutro que aprova execucao incondicionalmente."""

    name: ClassVar[str] = "NEUTRAL"
    is_neutral: ClassVar[bool] = True

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
    def to_snapshot(self) -> StateSnapshot:
        """Retorna um StateSnapshot neutro vinculado a esta instancia."""
        from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

        return StateSnapshot(state=self)
