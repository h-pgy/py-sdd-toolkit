"""Modelo imutavel de resultado de execucao da camada de aplicacao."""

from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.protocol import ResultProtocol

TOutput_co = TypeVar("TOutput_co", covariant=True)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
def _default_state() -> StateSnapshot:
    return NeutralState().to_snapshot()


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @model_validator(mode="after")
    def _validate_status_error_invariant(self) -> ExecutionResult[TOutput_co]:
        if self.status == ResultStatus.OK and self.error is not None:
            raise ValueError("ExecutionResult com status=OK não pode conter error.")
        if self.status != ResultStatus.OK and self.error is None:
            raise ValueError("ExecutionResult com status!=OK exige error preenchido.")
        return self

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def is_ok(self) -> bool:
        """Indica se o resultado representa execucao bem-sucedida."""
        return self.status == ResultStatus.OK

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def has_errors(self) -> bool:
        """Indica se o resultado carrega erro estruturado."""
        return self.error is not None

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @property
    def has_warnings(self) -> bool:
        """Indica se o resultado possui avisos registrados."""
        return bool(self.warnings)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    def has_error_code(self, code: ErrorCode) -> bool:
        """Verifica se o resultado contem erro com o codigo especificado."""
        return self.error is not None and self.error.code == code

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    def violation_rules(self) -> tuple[str, ...]:
        """Retorna os nomes das regras violadas em ordem de declaracao."""
        if self.error is None:
            return ()
        return tuple(violation.rule for violation in self.error.violations)


if TYPE_CHECKING:
    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    def _assert_result_protocol_conformance(
        result: ExecutionResult[TOutput_co],
    ) -> ResultProtocol[TOutput_co]:
        return result
