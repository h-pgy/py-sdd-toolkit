"""Fachada pública da camada CLI do py-sdd-toolkit (stub TDD)."""

from py_sdd_toolkit.cli.formatters import (
    SCHEMA_VERSION,
    FormattedNextAction,
    HumanResultFormatter,
    JsonEnvelope,
    JsonResultFormatter,
    NextActionFormatter,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE, CliMode
from py_sdd_toolkit.cli.parser import (
    CliAgentCommandBinding,
    CliCommandBindingProtocol,
    CliHumanCommandBinding,
)
from py_sdd_toolkit.cli.utils import (
    params_to_cli_flags,
    resolve_exit_code,
    serialize_json,
)

__all__: list[str] = []

_ = (
    SCHEMA_VERSION,
    STATUS_TO_EXIT_CODE,
    CliAgentCommandBinding,
    CliCommandBindingProtocol,
    CliHumanCommandBinding,
    CliMode,
    FormattedNextAction,
    HumanResultFormatter,
    JsonEnvelope,
    JsonResultFormatter,
    NextActionFormatter,
    ResultFormatterProtocol,
    params_to_cli_flags,
    resolve_exit_code,
    serialize_json,
)
