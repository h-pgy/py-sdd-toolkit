# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_03_modelos_e_contexto_estado/TASK.md
"""Modelo imutavel StateSnapshot."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, model_serializer, model_validator

from py_sdd_toolkit.application.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
)


class StateSnapshot(BaseModel):
    """Retrato imutavel e tipado do estado avaliado no fluxo SDD."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    state: AbstractState
    spec_state: AbstractSpecState | None = None
    task_state: AbstractTaskState | None = None

    @model_validator(mode="after")
    def _validate_neutral_invariant(self) -> StateSnapshot:
        if self.state.is_neutral and (
            self.spec_state is not None or self.task_state is not None
        ):
            raise ValueError(
                "Estado neutro nao pode conter spec_state ou task_state."
            )
        return self

    @property
    def name(self) -> str:
        """Retorna o nome canonico do estado principal."""
        return self.state.name

    @property
    def is_neutral(self) -> bool:
        """Indica se o estado principal e neutro."""
        return self.state.is_neutral

    @model_serializer(mode="plain")
    def _serialize_model(self) -> dict[str, str | bool | None]:
        return {
            "name": self.state.name,
            "is_neutral": self.state.is_neutral,
            "spec_state": self.spec_state.name if self.spec_state is not None else None,
            "task_state": self.task_state.name if self.task_state is not None else None,
        }
