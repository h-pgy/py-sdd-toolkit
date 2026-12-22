"""Protocolo agnostico de leitura de resultados da camada de aplicacao."""

from __future__ import annotations

from typing import Protocol, TypeVar

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

TOutput_co = TypeVar("TOutput_co", covariant=True)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
class ResultProtocol(Protocol[TOutput_co]):
    """Contrato estrutural somente leitura para resultados de execucao."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def status(self) -> ResultStatus: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def action(self) -> str: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def data(self) -> TOutput_co | None: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def error(self) -> ExecutionError | None: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def warnings(self) -> tuple[WarningItem, ...]: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def next_action(self) -> NextAction | None: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def context(self) -> WorkflowContext: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def state(self) -> StateSnapshot: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def is_ok(self) -> bool: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def has_errors(self) -> bool: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def has_warnings(self) -> bool: ...
