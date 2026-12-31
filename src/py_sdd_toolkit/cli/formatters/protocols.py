# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Contrato dos formatadores da camada CLI."""

from typing import Any, Protocol

from py_sdd_toolkit.application.results.execution import ExecutionResult


class ResultFormatterProtocol(Protocol):
    """Protocolo estrutural de formatador de resultados da CLI."""

    def __call__(self, result: ExecutionResult[Any]) -> str: ...
