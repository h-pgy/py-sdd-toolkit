"""Protocolos estruturais do subpacote cli/runner."""

from collections.abc import Sequence
from typing import Protocol

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliRunnerProtocol(Protocol):
    def __call__(self, argv: Sequence[str] | None = None) -> int: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliBootstrapErrorHandlerProtocol(Protocol):
    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int: ...
