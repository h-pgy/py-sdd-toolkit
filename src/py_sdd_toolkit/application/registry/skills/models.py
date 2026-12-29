# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_02_skill_registry/TASK.md
from pydantic import BaseModel, ConfigDict


class SkillDescriptor(BaseModel):
    """Descritor imutavel de uma skill SDD registrada."""

    model_config = ConfigDict(frozen=True)

    name: str
    description: str
