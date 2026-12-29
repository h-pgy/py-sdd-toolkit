# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_02_skill_registry/TASK.md
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)


class SkillNotFoundError(BlockedActionError):
    """Excecao lancada quando uma skill nao esta registrada."""

    def __init__(self, skill_name: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Skill não registrada: '{skill_name}'.",
        )


class DuplicateSkillError(InternalApplicationError):
    """Excecao lancada ao tentar registrar uma skill duplicada."""

    def __init__(self, skill_name: str) -> None:
        super().__init__(f"Skill já registrada: '{skill_name}'.")
