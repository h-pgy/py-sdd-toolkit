"""Catálogo de ações registradas e validação de NextAction."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from py_sdd_toolkit.app.enums import ActionActor
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.app.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.models.next_action import NextAction


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
class ActionRegistry:
    """Catálogo em memória de ações do toolkit e validador de NextAction."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __init__(self) -> None:
        self._actions: dict[str, ActionDescriptor] = {}

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def register(self, descriptor: ActionDescriptor) -> None:
        if self.has(descriptor.action):
            raise DuplicateActionError(descriptor.action)
        self._actions[descriptor.action] = descriptor

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def get(self, action: str) -> ActionDescriptor:
        if not self.has(action):
            raise ActionNotFoundError(action)
        return self._actions[action]

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def has(self, action: str) -> bool:
        return action in self._actions

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def list_actions(self) -> tuple[ActionDescriptor, ...]:
        return tuple(self._actions.values())

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def input_schema(self, action: str) -> dict[str, Any]:
        return self.get(action).input_model.model_json_schema()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def validate_next_action(self, next_action: NextAction) -> None:
        if next_action.is_external:
            if next_action.actor != ActionActor.HUMAN:
                raise BlockedActionError(
                    code=ErrorCode.INVALID_ARGUMENT,
                    message="Ação externa exige actor=human.",
                )
            return
        if not self.has(next_action.action):
            raise ActionNotFoundError(next_action.action)
