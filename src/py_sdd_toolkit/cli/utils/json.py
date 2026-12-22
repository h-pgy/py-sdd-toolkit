"""Serialização JSON da camada CLI."""

import json
from typing import Any

from pydantic import BaseModel


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def serialize_json(value: Any, *, sort_keys: bool = False) -> str:
    """Normaliza modelos Pydantic e serializa o valor em JSON UTF-8."""
    payload = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
    return json.dumps(payload, ensure_ascii=False, sort_keys=sort_keys)
