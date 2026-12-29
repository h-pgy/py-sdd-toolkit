# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
"""Colaborador callable para validação de pré-condições de estado em duas fases."""

from collections.abc import Callable

from py_sdd_toolkit.application.error_handling.exceptions import InternalApplicationError
from py_sdd_toolkit.application.state.base import AbstractState, NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot
from py_sdd_toolkit.application.state.protocols import StateValidatorPort


class StatePreconditionValidator:
    """Valida invariantes (Fase 1) e pré-condições (Fase 2) para um BaseUseCase."""

    def __init__(
        self,
        *,
        required_states: tuple[type[AbstractState], ...],
        state_validator: StateValidatorPort | None = None,
        initial_state: AbstractState | None = None,
    ) -> None:
        self._required_states = required_states
        self._state_validator = state_validator
        self._initial_state = self._resolve_initial_state(initial_state)

    @staticmethod
    def _resolve_initial_state(initial_state: AbstractState | None) -> AbstractState:
        if initial_state is not None:
            return initial_state
        return NeutralState()

    def __call__(
        self,
        context: WorkflowContext,
        *,
        action: str,
        on_state_evaluated: Callable[[StateSnapshot], None] | None = None,
    ) -> StateSnapshot:
        if self._required_states == (NeutralState,):
            return self._initial_state.to_snapshot()
        if self._state_validator is None:
            raise InternalApplicationError(
                f"StateValidatorPort ausente para ação com pré-condições: '{action}'."
            )
        invariant_state = self._state_validator.validate_invariants(context)
        if on_state_evaluated is not None:
            on_state_evaluated(invariant_state.to_snapshot())
        evaluated = self._state_validator.assert_preconditions(context, self._required_states)
        return evaluated.to_snapshot()
