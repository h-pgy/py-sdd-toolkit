# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_01_gestao_de_erros/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
from __future__ import annotations

from typing import TYPE_CHECKING

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.models import ErrorViolation

if TYPE_CHECKING:
    from py_sdd_toolkit.application.results.models.next_action import NextAction
    from py_sdd_toolkit.application.results.models.warning import WarningItem
    from py_sdd_toolkit.application.state.models.context import WorkflowContext
    from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot


class ApplicationError(Exception):
    """Excecao raiz para falhas tratadas na camada de aplicacao.

    `context`, `state` e `warnings` ficam fora do construtor: quem levanta o erro nao os
    conhece, e o caso de uso os preenche antes de deixar o erro subir.
    """

    context: WorkflowContext | None = None
    state: StateSnapshot | None = None
    warnings: tuple[WarningItem, ...] = ()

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


class InternalApplicationError(ApplicationError):
    """Excecao para falhas internas inesperadas da camada de aplicacao."""

    def __init__(self, message: str, *, log_path: str | None = None) -> None:
        super().__init__(
            code=ErrorCode.INTERNAL_ERROR,
            message=message,
            status=ResultStatus.ERROR,
            log_path=log_path,
        )
