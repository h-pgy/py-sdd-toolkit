"""Formatação de parâmetros para flags CLI."""

import shlex
from collections.abc import Mapping, Sequence
from typing import Any


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
def params_to_cli_flags(params: Mapping[str, Any]) -> str:
    """Converte um mapeamento em flags CLI determinísticas e seguras para shell."""
    tokens: list[str] = []
    for key in sorted(params):
        value = params[key]
        flag = f"--{key.replace('_', '-')}"
        if value is None or value is False:
            continue
        if value is True:
            tokens.append(flag)
        elif isinstance(value, Sequence) and not isinstance(value, str | bytes):
            for item in value:
                tokens.extend((flag, shlex.quote(str(item))))
        else:
            tokens.extend((flag, shlex.quote(str(value))))
    return " ".join(tokens)
