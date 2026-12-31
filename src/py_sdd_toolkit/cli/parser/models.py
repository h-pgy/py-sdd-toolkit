# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Invocações lidas de `argv` e bindings de comando da camada CLI."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, TypeVar

from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.defaults import keep_payload, reject_args

TInput_contra = TypeVar("TInput_contra", contravariant=True)


@dataclass(frozen=True)
class HumanInvocation:
    """O que o `argv` do `sdd` pede."""

    action: str | None
    args: tuple[str, ...]
    as_json: bool


@dataclass(frozen=True)
class AgentInvocation:
    """O que o `argv` do `sdd_agent` pede: o schema de uma ação ou a execução dela."""

    action: str
    raw_input: str | None = None  # None: sem --input
    wants_schema: bool = False


class CliCommandBindingProtocol(Protocol[TInput_contra]):
    """Protocolo estrutural de binding de parse e renderização de comando CLI."""

    @property
    def action(self) -> str: ...

    @property
    def parse_args(self) -> Callable[[TInput_contra], str | Mapping[str, Any]]: ...

    @property
    def render(self) -> ResultFormatterProtocol: ...


@dataclass(frozen=True)
class CliHumanCommandBinding:
    """Como uma ação do `sdd` lê os argumentos e mostra o resultado."""

    action: str
    parse_args: Callable[[Sequence[str]], Mapping[str, Any]] = reject_args
    render: ResultFormatterProtocol = field(default_factory=HumanResultFormatter)


@dataclass(frozen=True)
class CliAgentCommandBinding:
    """Como uma ação do `sdd_agent` lê o JSON e mostra o resultado."""

    action: str
    parse_args: Callable[[str], str | Mapping[str, Any]] = keep_payload
    render: ResultFormatterProtocol = field(
        default_factory=lambda: JsonResultFormatter(mode=CliMode.AGENT)
    )
