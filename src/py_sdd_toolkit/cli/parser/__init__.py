# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Fachada do subpacote de parser e bindings da camada CLI."""

from py_sdd_toolkit.cli.parser.argv import AgentArgvParser, parse_human_argv
from py_sdd_toolkit.cli.parser.models import (
    AgentInvocation,
    CliAgentCommandBinding,
    CliHumanCommandBinding,
    HumanInvocation,
)
from py_sdd_toolkit.cli.parser.stdin import AgentPayloadReader

__all__ = [
    "AgentArgvParser",
    "AgentInvocation",
    "AgentPayloadReader",
    "CliAgentCommandBinding",
    "CliHumanCommandBinding",
    "HumanInvocation",
    "parse_human_argv",
]
