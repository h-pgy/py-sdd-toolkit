# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Fachada do subpacote de formatadores da camada CLI."""

from py_sdd_toolkit.cli.formatters.error import build_error_result
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import (
    SCHEMA_VERSION,
    FormattedNextAction,
    JsonEnvelope,
)
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.formatters.protocols import ResultFormatterProtocol

__all__ = [
    "SCHEMA_VERSION",
    "FormattedNextAction",
    "HumanResultFormatter",
    "JsonEnvelope",
    "JsonResultFormatter",
    "NextActionFormatter",
    "ResultFormatterProtocol",
    "build_error_result",
]
