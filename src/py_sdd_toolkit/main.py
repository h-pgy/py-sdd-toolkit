"""Entrypoints minimos de linha de comando (sdd e sdd_agent)."""

from collections.abc import Sequence


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def main(argv: Sequence[str] | None = None) -> int:
    raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
def main_agent(argv: Sequence[str] | None = None) -> int:
    raise NotImplementedError
