"""Port de validacao de estado em duas fases da camada de aplicacao."""

from typing import Protocol

from py_sdd_toolkit.app.state.base import AbstractState
from py_sdd_toolkit.app.state.models.context import WorkflowContext


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/04_estados_abstratos_e_validador/TASK.md
class StateValidatorPort(Protocol):
    """Contrato estrutural para validacao de estado em duas fases.

    Fase 1 (``validate_invariants``): valida integridade estrutural e lanca
    ``CorruptedStateError`` em caso de violacao de invariantes.
    Fase 2 (``assert_preconditions``): valida se o estado atual satisfaz
    ``required_states`` e lanca ``BlockedActionError`` em caso negativo.
    """

    def validate_invariants(self, context: WorkflowContext) -> AbstractState: ...

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState: ...
