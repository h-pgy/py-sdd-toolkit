# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
"""Formatador de NextAction por modo de operação da CLI."""

import shlex

from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import params_to_cli_flags, serialize_json


class NextActionFormatter:
    """Adapta um NextAction de aplicação para o modo humano ou agente da CLI."""

    def __call__(self, next_action: NextAction, mode: CliMode) -> FormattedNextAction:
        """Formata o próximo passo conforme o modo da CLI."""
        return self._format(next_action, mode)

    def _format(self, next_action: NextAction, mode: CliMode) -> FormattedNextAction:
        return FormattedNextAction(
            actor=next_action.actor.value,
            command=self._format_command(next_action, mode),
            skill=next_action.skill.name if next_action.skill is not None else None,
        )

    def _format_command(self, next_action: NextAction, mode: CliMode) -> str:
        if next_action.is_external:
            return next_action.action
        if mode == CliMode.AGENT:
            return self._format_agent_command(next_action)
        return self._format_human_command(next_action)

    def _format_agent_command(self, next_action: NextAction) -> str:
        if not next_action.params:
            return f"sdd_agent {next_action.action}"
        payload = serialize_json(dict(next_action.params), sort_keys=True)
        return f"sdd_agent {next_action.action} --input {shlex.quote(payload)}"

    def _format_human_command(self, next_action: NextAction) -> str:
        flags = params_to_cli_flags(next_action.params)
        return f"sdd {next_action.action} {flags}".strip()
