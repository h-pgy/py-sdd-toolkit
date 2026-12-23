"""Parser puro de argv para o modo agente da CLI."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.router.models import AgentInvocation


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentArgvParser:
    """Stub mínimo de AgentArgvParser para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str]) -> AgentInvocation:
        raise NotImplementedError
