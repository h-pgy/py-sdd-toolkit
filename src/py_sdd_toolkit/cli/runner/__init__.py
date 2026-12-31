# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Fachada pública do subpacote cli/runner."""

from py_sdd_toolkit.cli.runner.factory import build_cli_runner
from py_sdd_toolkit.cli.runner.runner import CliRunner

__all__ = ["CliRunner", "build_cli_runner"]
