"""Fachada do subpacote de parser/bindings da camada CLI (stub TDD)."""

from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol

__all__: list[str] = []

_ = (CliAgentCommandBinding, CliCommandBindingProtocol, CliHumanCommandBinding)
