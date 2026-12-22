"""Catálogo de ações registradas e validação de NextAction."""

from typing import Any

from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.results.models.next_action import NextAction


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
class ActionRegistry:
    """Catálogo em memória de ações do toolkit e validador de NextAction."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __init__(self) -> None:
        self._actions: dict[str, ActionDescriptor] = {}

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def register(self, descriptor: ActionDescriptor) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def get(self, action: str) -> ActionDescriptor:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def has(self, action: str) -> bool:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def list_actions(self) -> tuple[ActionDescriptor, ...]:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def input_schema(self, action: str) -> dict[str, Any]:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def validate_next_action(self, next_action: NextAction) -> None:
        raise NotImplementedError
