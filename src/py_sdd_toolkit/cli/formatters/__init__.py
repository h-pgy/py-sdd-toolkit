"""Fachada do subpacote de formatadores da camada CLI (stub TDD)."""

from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import (
    SCHEMA_VERSION,
    FormattedNextAction,
    JsonEnvelope,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter

__all__: list[str] = []

_ = (
    SCHEMA_VERSION,
    FormattedNextAction,
    HumanResultFormatter,
    JsonEnvelope,
    JsonResultFormatter,
    NextActionFormatter,
    ResultFormatterProtocol,
)
