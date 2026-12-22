"""Validador fail-fast de payloads de entrada para ações registradas."""

import json
from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, ValidationError

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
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
        data = self._parse_payload(raw_payload)
        return self._validate_model(descriptor, data)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def _parse_payload(self, raw_payload: str | Mapping[str, Any]) -> object:
        if not isinstance(raw_payload, str):
            return dict(raw_payload)
        try:
            return json.loads(raw_payload)
        except json.JSONDecodeError as exc:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message="Payload JSON inválido.",
                violations=(
                    ErrorViolation(
                        rule="invalid_json",
                        target="input",
                        detail=exc.msg,
                    ),
                ),
            ) from exc

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def _validate_model(
        self,
        descriptor: ActionDescriptor,
        data: object,
    ) -> BaseModel:
        try:
            return descriptor.input_model.model_validate(data)
        except ValidationError as exc:
            violations = tuple(
                ErrorViolation(
                    rule=err["type"],
                    target=".".join(str(part) for part in err["loc"]) or "input",
                    detail=err["msg"],
                )
                for err in exc.errors()
            )
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Argumentos inválidos para ação '{descriptor.action}'.",
                violations=violations,
            ) from exc
