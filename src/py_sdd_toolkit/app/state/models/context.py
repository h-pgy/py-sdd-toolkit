"""Modelo imutavel WorkflowContext."""

from pydantic import BaseModel, ConfigDict


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
class WorkflowContext(BaseModel):
    """Contexto imutavel de localizacao do fluxo SDD no repositorio."""

    model_config = ConfigDict(frozen=True)

    branch: str | None = None
    epic: str | None = None
    spec_dir: str | None = None
    task_dir: str | None = None
