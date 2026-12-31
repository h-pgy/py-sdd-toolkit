# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Leitura padrão dos argumentos, para a ação que não define a própria."""

from collections.abc import Mapping, Sequence
from typing import Any


def reject_args(args: Sequence[str]) -> Mapping[str, Any]:
    """Padrão do `sdd`: a ação que não define como ler argumentos não aceita nenhum."""
    raise NotImplementedError


def keep_payload(raw_payload: str) -> str | Mapping[str, Any]:
    """Padrão do `sdd_agent`: o JSON segue como veio, para a validação da entrada."""
    raise NotImplementedError
