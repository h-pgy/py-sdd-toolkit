# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_12_falha_ao_escrever_erro/TASK.md
"""Fachada do subpacote de utilitários da camada CLI."""

from py_sdd_toolkit.cli.utils.exit_code import resolve_exit_code
from py_sdd_toolkit.cli.utils.flags import params_to_cli_flags
from py_sdd_toolkit.cli.utils.json import escape_non_ascii, serialize_json

__all__ = [
    "escape_non_ascii",
    "params_to_cli_flags",
    "resolve_exit_code",
    "serialize_json",
]
