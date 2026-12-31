# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_11_recusa_de_chave_desconhecida/TASK.md
"""Validador fail-fast de payloads de entrada para ações registradas."""

import json
from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, ValidationError

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.application.error_handling.models import ErrorViolation
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor


class ActionInputValidator:
    """Parseia e valida payloads brutos contra o InputDTO de um ActionDescriptor."""

    def __call__(
        self,
        descriptor: ActionDescriptor[BaseModel],
        raw_payload: str | Mapping[str, Any],
    ) -> BaseModel:
        data = self._parse_payload(raw_payload)
        return self._validate_model(descriptor, data)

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

    def _validate_model(
        self,
        descriptor: ActionDescriptor[BaseModel],
        data: object,
    ) -> BaseModel:
        try:
            return descriptor.input_model.model_validate(data, extra="forbid")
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
