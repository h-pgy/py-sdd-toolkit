# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
"""Conversão de exceção em resposta da CLI."""

from typing import Never

from py_sdd_toolkit.application.results.execution import ExecutionResult


def build_error_result(command: str, exc: Exception) -> ExecutionResult[Never]:
    """Converte qualquer exceção no resultado de erro do comando informado."""
    raise NotImplementedError
