# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Montagem do `CliRunner` e bindings do projeto."""

import sys
from collections.abc import Mapping
from types import MappingProxyType

from py_sdd_toolkit.application.bootstrap import build_shared_context
from py_sdd_toolkit.cli.models import CliIO, CliMode
from py_sdd_toolkit.cli.parser import CliAgentCommandBinding, CliHumanCommandBinding
from py_sdd_toolkit.cli.runner.runner import CliRunner

HUMAN_BINDINGS: Mapping[str, CliHumanCommandBinding] = MappingProxyType({})
AGENT_BINDINGS: Mapping[str, CliAgentCommandBinding] = MappingProxyType({})


def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = HUMAN_BINDINGS,
    agent_bindings: Mapping[str, CliAgentCommandBinding] = AGENT_BINDINGS,
) -> CliRunner:
    """Monta o `CliRunner` de um modo com os streams do processo."""
    return CliRunner(
        mode=mode,
        context_factory=build_shared_context,
        io=CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr),
        human_bindings=human_bindings,
        agent_bindings=agent_bindings,
    )
