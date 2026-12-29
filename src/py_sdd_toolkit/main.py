# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
"""Entrypoints mínimos de linha de comando (sdd e sdd_agent)."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.runner import CliRunnerFactory


def main(argv: Sequence[str] | None = None) -> int:
    """Entrypoint humano (sdd)."""
    return CliRunnerFactory().create(CliMode.HUMAN)(argv)


def main_agent(argv: Sequence[str] | None = None) -> int:
    """Entrypoint para agentes (sdd_agent)."""
    return CliRunnerFactory().create(CliMode.AGENT)(argv)
