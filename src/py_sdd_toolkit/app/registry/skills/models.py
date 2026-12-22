from pydantic import BaseModel, ConfigDict


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/02_skill_registry/TASK.md
class SkillDescriptor(BaseModel):
    """Descritor imutavel de uma skill SDD registrada."""

    model_config = ConfigDict(frozen=True)

    name: str
    description: str
