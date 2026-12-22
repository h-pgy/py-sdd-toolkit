"""Formatador de NextAction por modo da CLI (stub TDD)."""

from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction
from py_sdd_toolkit.cli.models import CliMode


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class NextActionFormatter:
    """Stub do formatador de NextAction."""

    def __call__(self, next_action: NextAction, mode: CliMode) -> FormattedNextAction:
        raise NotImplementedError
