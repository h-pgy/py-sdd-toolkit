"""Parser puro de argv para o modo humano da CLI."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.router.models import HumanInvocation


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class HumanArgvParser:
    """Stub mínimo de HumanArgvParser para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str]) -> HumanInvocation:
        raise NotImplementedError
