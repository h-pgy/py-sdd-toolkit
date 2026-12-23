"""Entrypoints mínimos de linha de comando (sdd e sdd_agent)."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.runner import CliRunnerFactory


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def main(argv: Sequence[str] | None = None) -> int:
    """Entrypoint humano (sdd)."""
    return CliRunnerFactory().create(CliMode.HUMAN)(argv)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def main_agent(argv: Sequence[str] | None = None) -> int:
    """Entrypoint para agentes (sdd_agent)."""
    return CliRunnerFactory().create(CliMode.AGENT)(argv)
