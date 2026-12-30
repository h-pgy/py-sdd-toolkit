# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Catálogo de ações registradas."""

from typing import Any

from pydantic import BaseModel

from py_sdd_toolkit.application.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor


class ActionRegistry:
    """Catálogo em memória de ações do toolkit."""

    def __init__(self) -> None:
        self._actions: dict[str, ActionDescriptor[BaseModel]] = {}

    def register(self, descriptor: ActionDescriptor[Any]) -> None:
        if self.has(descriptor.action):
            raise DuplicateActionError(descriptor.action)
        self._actions[descriptor.action] = descriptor

    def get(self, action: str) -> ActionDescriptor[BaseModel]:
        if not self.has(action):
            raise ActionNotFoundError(action)
        return self._actions[action]

    def has(self, action: str) -> bool:
        return action in self._actions

    def list_actions(self) -> tuple[ActionDescriptor[BaseModel], ...]:
        return tuple(self._actions.values())

    def input_schema(self, action: str) -> dict[str, Any]:
        return self.get(action).input_model.model_json_schema()
