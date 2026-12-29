# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
"""Protocolo de binding de comandos da camada CLI."""

from collections.abc import Callable, Mapping
from typing import Any, Protocol, TypeVar

from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol

TInput_contra = TypeVar("TInput_contra", contravariant=True)


class CliCommandBindingProtocol(Protocol[TInput_contra]):
    """Protocolo estrutural de binding de parse e renderização de comando CLI."""

    @property
    def action(self) -> str: ...

    @property
    def parse_args(self) -> Callable[[TInput_contra], str | Mapping[str, Any]]: ...

    @property
    def render(self) -> ResultFormatterProtocol: ...
