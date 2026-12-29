# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_06_protocolo_e_execution_result/TASK.md
"""Protocolo agnostico de leitura de resultados da camada de aplicacao."""

from __future__ import annotations

from typing import Protocol, TypeVar

from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

TOutput_co = TypeVar("TOutput_co", covariant=True)


class ResultProtocol(Protocol[TOutput_co]):
    """Contrato estrutural somente leitura para resultados de execucao."""

    @property
    def status(self) -> ResultStatus: ...

    @property
    def action(self) -> str: ...

    @property
    def data(self) -> TOutput_co | None: ...

    @property
    def error(self) -> ExecutionError | None: ...

    @property
    def warnings(self) -> tuple[WarningItem, ...]: ...

    @property
    def next_action(self) -> NextAction | None: ...

    @property
    def context(self) -> WorkflowContext: ...

    @property
    def state(self) -> StateSnapshot: ...

    @property
    def is_ok(self) -> bool: ...

    @property
    def has_errors(self) -> bool: ...

    @property
    def has_warnings(self) -> bool: ...
