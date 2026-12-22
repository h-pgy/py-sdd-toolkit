from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/02_skill_registry/TASK.md
class SkillNotFoundError(BlockedActionError):
    """Excecao lancada quando uma skill nao esta registrada."""

    def __init__(self, skill_name: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Skill não registrada: '{skill_name}'.",
        )


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/02_skill_registry/TASK.md
class DuplicateSkillError(InternalApplicationError):
    """Excecao lancada ao tentar registrar uma skill duplicada."""

    def __init__(self, skill_name: str) -> None:
        super().__init__(f"Skill já registrada: '{skill_name}'.")
