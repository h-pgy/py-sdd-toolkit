# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_06_protocolo_e_execution_result/TASK.md
"""Modelo imutavel de resultado de execucao da camada de aplicacao."""

from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.results.status import ResultStatus
from py_sdd_toolkit.application.state.base import NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

if TYPE_CHECKING:
    from py_sdd_toolkit.application.results.protocol import ResultProtocol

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
    def has_errors(self) -> bool:
        """Indica se o resultado carrega erro estruturado."""
        return self.error is not None

    @property
    def has_warnings(self) -> bool:
        """Indica se o resultado possui avisos registrados."""
        return bool(self.warnings)

    def has_error_code(self, code: ErrorCode) -> bool:
        """Verifica se o resultado contem erro com o codigo especificado."""
        return self.error is not None and self.error.code == code

    def violation_rules(self) -> tuple[str, ...]:
        """Retorna os nomes das regras violadas em ordem de declaracao."""
        if self.error is None:
            return ()
        return tuple(violation.rule for violation in self.error.violations)


if TYPE_CHECKING:
    def _assert_result_protocol_conformance(
        result: ExecutionResult[TOutput_co],
    ) -> ResultProtocol[TOutput_co]:
        return result
