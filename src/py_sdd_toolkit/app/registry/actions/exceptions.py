"""Exceções de domínio do submódulo de registro de ações."""

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
class ActionNotFoundError(BlockedActionError):
    """Lançada quando uma ação solicitada não está registrada."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __init__(self, action: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Ação não registrada: '{action}'.",
        )


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
class DuplicateActionError(InternalApplicationError):
    """Lançada ao tentar registrar uma ação já existente no catálogo."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __init__(self, action: str) -> None:
        super().__init__(f"Ação já registrada: '{action}'.")
