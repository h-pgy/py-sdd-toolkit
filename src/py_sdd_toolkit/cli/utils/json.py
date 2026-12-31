# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_12_falha_ao_escrever_erro/TASK.md
"""Serialização JSON da camada CLI."""

import json
import re
from typing import Any

from pydantic import BaseModel


def serialize_json(value: Any, *, sort_keys: bool = False) -> str:
    """Normaliza modelos Pydantic e serializa o valor em JSON UTF-8."""
    payload = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
    return json.dumps(payload, ensure_ascii=False, sort_keys=sort_keys)


def escape_non_ascii(text: str) -> str:
    """Troca cada caractere fora do ASCII de um JSON pelo escape `\\uXXXX`."""
    return re.sub(r"[^\x00-\x7f]", lambda match: json.dumps(match.group())[1:-1], text)
