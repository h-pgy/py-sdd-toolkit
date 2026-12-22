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
