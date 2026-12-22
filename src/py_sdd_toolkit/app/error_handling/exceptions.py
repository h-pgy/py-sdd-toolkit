from __future__ import annotations

from typing import TYPE_CHECKING

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
from py_sdd_toolkit.app.results.status import ResultStatus

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.models.next_action import (  # type: ignore[import-untyped]
        NextAction,
    )


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ApplicationError(Exception):
    """Excecao raiz para falhas tratadas na camada de aplicacao."""

    def __init__(
        self,
        *,
        code: ErrorCode,
        message: str,
        status: ResultStatus,
        violations: tuple[ErrorViolation, ...] = (),
        log_path: str | None = None,
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.violations = violations
        self.log_path = log_path
        self.next_action = next_action


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class BlockedActionError(ApplicationError):
    """Excecao para bloqueios de pre-condicao, validacao ou gate."""

    def __init__(
        self,
        *,
        code: ErrorCode,
        message: str,
        violations: tuple[ErrorViolation, ...] = (),
        log_path: str | None = None,
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            status=ResultStatus.BLOCKED,
            violations=violations,
            log_path=log_path,
            next_action=next_action,
        )


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class CorruptedStateError(ApplicationError):
    """Excecao para violacoes estruturais de invariantes de estado."""

    def __init__(
        self,
        *,
        code: ErrorCode = ErrorCode.INVARIANT_VIOLATION,
        message: str,
        violations: tuple[ErrorViolation, ...] = (),
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            status=ResultStatus.CORRUPTED,
            violations=violations,
            next_action=next_action,
        )


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class InternalApplicationError(ApplicationError):
    """Excecao para falhas internas inesperadas da camada de aplicacao."""

    def __init__(self, message: str, *, log_path: str | None = None) -> None:
        super().__init__(
            code=ErrorCode.INTERNAL_ERROR,
            message=message,
            status=ResultStatus.ERROR,
            log_path=log_path,
        )
