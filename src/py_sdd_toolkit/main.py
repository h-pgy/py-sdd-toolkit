# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Entrypoints mínimos de linha de comando (sdd e sdd_agent)."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.runner import build_cli_runner


def main(argv: Sequence[str] | None = None) -> int:
    """Entrypoint humano (sdd)."""
    return build_cli_runner(CliMode.HUMAN).run(argv)


def main_agent(argv: Sequence[str] | None = None) -> int:
    """Entrypoint para agentes (sdd_agent)."""
    return build_cli_runner(CliMode.AGENT).run(argv)
