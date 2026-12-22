"""Fachada do subpacote de utilitários da camada CLI (stub TDD)."""

from py_sdd_toolkit.cli.utils.exit_code import resolve_exit_code
from py_sdd_toolkit.cli.utils.flags import params_to_cli_flags
from py_sdd_toolkit.cli.utils.json import serialize_json

__all__: list[str] = []

_ = (params_to_cli_flags, resolve_exit_code, serialize_json)
