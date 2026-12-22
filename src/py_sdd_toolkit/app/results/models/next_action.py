"""Modelos de proxima acao e ator da camada de resultados."""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    field_validator,
    model_validator,
)

from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
def _empty_params() -> Mapping[str, Any]:
    return MappingProxyType({})


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
class ActionActor(StrEnum):
    """Ator responsavel por executar a proxima acao sugerida."""

    AGENT = "agent"
    HUMAN = "human"


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
class NextAction(BaseModel):
    """Representa o proximo passo sugerido apos uma execucao."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    actor: ActionActor
    action: str
    params: Mapping[str, Any] = Field(default_factory=_empty_params)
    skill: SkillDescriptor | None = None
    is_external: bool = False

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
    @field_validator("params", mode="after")
    @classmethod
    def _freeze_params(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        return MappingProxyType(dict(value))

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
    @field_serializer("params")
    def _serialize_params(self, value: Mapping[str, Any]) -> dict[str, Any]:
        return dict(value)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
    @model_validator(mode="after")
    def _validate_external_actor(self) -> NextAction:
        if self.is_external and self.actor != ActionActor.HUMAN:
            raise ValueError("Ações externas (is_external=True) exigem actor=ActionActor.HUMAN.")
        return self
