"""Validador fail-fast de payloads de entrada para ações registradas."""

from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel

from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
class ActionInputValidator:
    """Parseia e valida payloads brutos contra o InputDTO de um ActionDescriptor."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __call__(
        self,
        descriptor: ActionDescriptor,
        raw_payload: str | Mapping[str, Any],
    ) -> BaseModel:
        raise NotImplementedError
