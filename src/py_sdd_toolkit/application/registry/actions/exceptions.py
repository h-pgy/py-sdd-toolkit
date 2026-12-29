# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TASK.md
"""Exceções de domínio do submódulo de registro de ações."""

from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)


class ActionNotFoundError(BlockedActionError):
    """Lançada quando uma ação solicitada não está registrada."""

    def __init__(self, action: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Ação não registrada: '{action}'.",
        )


class DuplicateActionError(InternalApplicationError):
    """Lançada ao tentar registrar uma ação já existente no catálogo."""

    def __init__(self, action: str) -> None:
        super().__init__(f"Ação já registrada: '{action}'.")
