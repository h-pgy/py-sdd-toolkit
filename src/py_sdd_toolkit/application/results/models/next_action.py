# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_05_modelos_resultado/TASK.md
"""Modelos de proxima acao e ator da camada de resultados."""

from __future__ import annotations

from collections.abc import Mapping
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

from py_sdd_toolkit.application.enums import ActionActor
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor

__all__ = ["ActionActor", "NextAction"]


def _empty_params() -> Mapping[str, Any]:
    return MappingProxyType({})


class NextAction(BaseModel):
    """Representa o proximo passo sugerido apos uma execucao."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    actor: ActionActor
    action: str
    params: Mapping[str, Any] = Field(default_factory=_empty_params)
    skill: SkillDescriptor | None = None
    is_external: bool = False

    @field_validator("params", mode="after")
    @classmethod
    def _freeze_params(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        return MappingProxyType(dict(value))

    @field_serializer("params")
    def _serialize_params(self, value: Mapping[str, Any]) -> dict[str, Any]:
        return dict(value)

    @model_validator(mode="after")
    def _validate_external_actor(self) -> NextAction:
        if self.is_external and self.actor != ActionActor.HUMAN:
            raise ValueError("Ações externas (is_external=True) exigem actor=ActionActor.HUMAN.")
        return self
