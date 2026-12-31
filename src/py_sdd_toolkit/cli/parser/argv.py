# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Leitura do `argv` do `sdd` e do `sdd_agent`."""

from collections.abc import Sequence

from py_sdd_toolkit.cli.parser.models import AgentInvocation, HumanInvocation


def parse_human_argv(argv: Sequence[str]) -> HumanInvocation:
    """Lê o `argv` do `sdd`: `--json` em qualquer posição, a ação e os argumentos dela."""
    raise NotImplementedError


class AgentArgvParser:
    """Lê o `argv` do `sdd_agent`: um pedido de schema ou um pedido de ação."""

    def parse(self, argv: Sequence[str]) -> AgentInvocation:
        raise NotImplementedError
