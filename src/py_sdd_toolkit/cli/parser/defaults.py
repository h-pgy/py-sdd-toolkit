# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Leitura padrão dos argumentos, para a ação que não define a própria."""

from collections.abc import Mapping, Sequence
from typing import Any

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import BlockedActionError


def reject_args(args: Sequence[str]) -> Mapping[str, Any]:
    """Padrão do `sdd`: a ação que não define como ler argumentos não aceita nenhum.

    `sdd status` devolve a entrada vazia, e a ação roda com os valores padrão.
    `sdd status --x y` é bloqueado, porque ninguém disse o que `--x` significa.
    """
    if args:
        raise BlockedActionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Esta ação não aceita argumentos: {' '.join(args)}.",
        )
    return {}


def keep_payload(raw_payload: str) -> str | Mapping[str, Any]:
    """Padrão do `sdd_agent`: o JSON segue como veio, para a validação da entrada."""
    return raw_payload
