# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
"""Serialização JSON da camada CLI."""

import json
from typing import Any

from pydantic import BaseModel


def serialize_json(value: Any, *, sort_keys: bool = False) -> str:
    """Normaliza modelos Pydantic e serializa o valor em JSON UTF-8."""
    payload = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
    return json.dumps(payload, ensure_ascii=False, sort_keys=sort_keys)
