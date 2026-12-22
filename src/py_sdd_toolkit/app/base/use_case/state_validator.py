"""Colaborador callable para validacao de pre-condicoes de estado em duas fases."""

from py_sdd_toolkit.app.state.base import AbstractState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.app.state.ports import StateValidatorPort


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class StatePreconditionValidator:
    """Valida invariantes (Fase 1) e pre-condicoes (Fase 2) para um BaseUseCase."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(
        self,
        *,
        required_states: tuple[type[AbstractState], ...],
        state_validator: StateValidatorPort | None = None,
        initial_state: AbstractState | None = None,
    ) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(self, context: WorkflowContext, *, action: str) -> StateSnapshot:
        raise NotImplementedError
