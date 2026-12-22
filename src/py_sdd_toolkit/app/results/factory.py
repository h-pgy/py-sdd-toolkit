"""Fabrica dedicada para construcao de instancias ExecutionResult."""

from __future__ import annotations

from typing import Never, TypeVar, overload

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

TOutput = TypeVar("TOutput")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
class ExecutionResultFactory:
    """Fabrica dedicada para criacao tipada de instancias ExecutionResult."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @overload
    @staticmethod
    def ok(
        *,
        action: str,
        data: None = None,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[None]: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @overload
    @staticmethod
    def ok(
        *,
        action: str,
        data: TOutput,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[TOutput]: ...

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @staticmethod
    def ok(
        *,
        action: str,
        data: TOutput | None = None,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[TOutput] | ExecutionResult[None]:
        """Constroi um ExecutionResult com status OK."""
        resolved_context = context if context is not None else WorkflowContext()
        resolved_state = state if state is not None else NeutralState().to_snapshot()
        if data is None:
            return ExecutionResult[None](
                status=ResultStatus.OK,
                action=action,
                data=None,
                warnings=warnings,
                next_action=next_action,
                context=resolved_context,
                state=resolved_state,
            )
        return ExecutionResult[TOutput](
            status=ResultStatus.OK,
            action=action,
            data=data,
            warnings=warnings,
            next_action=next_action,
            context=resolved_context,
            state=resolved_state,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @staticmethod
    def blocked(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]:
        """Constroi um ExecutionResult com status BLOCKED."""
        return ExecutionResultFactory._build_failure(
            status=ResultStatus.BLOCKED,
            action=action,
            error=error,
            warnings=warnings,
            next_action=next_action,
            context=context,
            state=state,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @staticmethod
    def corrupted(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]:
        """Constroi um ExecutionResult com status CORRUPTED."""
        return ExecutionResultFactory._build_failure(
            status=ResultStatus.CORRUPTED,
            action=action,
            error=error,
            warnings=warnings,
            next_action=next_action,
            context=context,
            state=state,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @staticmethod
    def failed(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]:
        """Constroi um ExecutionResult com status ERROR."""
        return ExecutionResultFactory._build_failure(
            status=ResultStatus.ERROR,
            action=action,
            error=error,
            warnings=warnings,
            next_action=next_action,
            context=context,
            state=state,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
    @staticmethod
    def _build_failure(
        *,
        status: ResultStatus,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...],
        next_action: NextAction | None,
        context: WorkflowContext | None,
        state: StateSnapshot | None,
    ) -> ExecutionResult[Never]:
        return ExecutionResult[Never](
            status=status,
            action=action,
            error=error,
            warnings=warnings,
            next_action=next_action,
            context=context if context is not None else WorkflowContext(),
            state=state if state is not None else NeutralState().to_snapshot(),
        )
