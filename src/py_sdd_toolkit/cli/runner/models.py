# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Modelos imutáveis do runner CLI."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from py_sdd_toolkit.cli.formatters.protocols import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


@dataclass(frozen=True)
class CliModeSpec:
    """Especificação de streams e política de erro por modo CLI."""

    io_factory: Callable[[], CliIO]
    force_json_errors: bool = False


@dataclass(frozen=True)
class CliRequest:
    """O que cada modo entrega ao passo comum do roteiro."""

    command: str
    read_payload: Callable[[], str | Mapping[str, Any]]
    formatter: ResultFormatterProtocol
    wants_schema: bool = False
