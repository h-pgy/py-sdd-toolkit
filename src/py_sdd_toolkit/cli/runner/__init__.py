"""Fachada pública do subpacote cli/runner."""

from py_sdd_toolkit.cli.runner.error_handler import CliBootstrapErrorHandler
from py_sdd_toolkit.cli.runner.factory import CliRunnerFactory
from py_sdd_toolkit.cli.runner.io_factories import (
    DEFAULT_MODE_SPECS,
    build_agent_io,
    build_human_io,
)
from py_sdd_toolkit.cli.runner.models import CliModeSpec
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)
from py_sdd_toolkit.cli.runner.runner import CliRunner

__all__ = [
    "DEFAULT_MODE_SPECS",
    "CliBootstrapErrorHandler",
    "CliBootstrapErrorHandlerProtocol",
    "CliModeSpec",
    "CliRunner",
    "CliRunnerFactory",
    "CliRunnerProtocol",
    "build_agent_io",
    "build_human_io",
]
