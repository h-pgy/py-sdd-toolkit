# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_06_protocolo_e_execution_result/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
"""Modelo imutavel de resultado de execucao da camada de aplicacao."""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.base import NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

TOutput_co = TypeVar("TOutput_co", covariant=True)


def _default_state() -> StateSnapshot:
    return NeutralState().to_snapshot()


class ExecutionResult(BaseModel, Generic[TOutput_co]):
    """Resultado imutavel e tipado de execucao de uma acao de aplicacao."""

    model_config = ConfigDict(frozen=True)

    status: ResultStatus
    action: str
    data: TOutput_co | None = None
    error: ExecutionError | None = None
    warnings: tuple[WarningItem, ...] = ()
    next_action: NextAction | None = None
    context: WorkflowContext = Field(default_factory=WorkflowContext)
    state: StateSnapshot = Field(default_factory=_default_state)

    @model_validator(mode="after")
    def _validate_status_error_invariant(self) -> ExecutionResult[TOutput_co]:
        if self.status == ResultStatus.OK and self.error is not None:
            raise ValueError("ExecutionResult com status=OK não pode conter error.")
        if self.status != ResultStatus.OK and self.error is None:
            raise ValueError("ExecutionResult com status!=OK exige error preenchido.")
        return self

    @property
    def is_ok(self) -> bool:
        """Indica se o resultado representa execucao bem-sucedida."""
        return self.status == ResultStatus.OK

    @property
    def has_warnings(self) -> bool:
        """Indica se o resultado possui avisos registrados."""
        return bool(self.warnings)
