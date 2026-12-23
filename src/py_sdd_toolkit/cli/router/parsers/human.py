"""Parser puro de argv para o modo humano da CLI."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.router.models import HumanInvocation


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class HumanArgvParser:
    """Extrai a flag global --json em qualquer posição, ação opcional e argumentos."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str]) -> HumanInvocation:
        return self._parse(argv)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _parse(self, argv: Sequence[str]) -> HumanInvocation:
        as_json = False
        remaining: list[str] = []
        for token in argv:
            if token == "--json":
                as_json = True
            else:
                remaining.append(token)
        if not remaining:
            return HumanInvocation(action=None, args=(), as_json=as_json)
        return HumanInvocation(
            action=remaining[0],
            args=tuple(remaining[1:]),
            as_json=as_json,
        )
