"""Protocolo de binding de comandos da camada CLI."""

from collections.abc import Callable, Mapping
from typing import Any, Protocol, TypeVar

from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol

TInput_contra = TypeVar("TInput_contra", contravariant=True)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class CliCommandBindingProtocol(Protocol[TInput_contra]):
    """Protocolo estrutural de binding de parse e renderização de comando CLI."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    @property
    def action(self) -> str: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    @property
    def parse_args(self) -> Callable[[TInput_contra], str | Mapping[str, Any]]: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    @property
    def render(self) -> ResultFormatterProtocol: ...
