# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_03_modelos_e_contexto_estado/TASK.md
"""Modelo imutavel WorkflowContext."""

from pydantic import BaseModel, ConfigDict


class WorkflowContext(BaseModel):
    """Contexto imutavel de localizacao do fluxo SDD no repositorio."""

    model_config = ConfigDict(frozen=True)

    branch: str | None = None
    epic: str | None = None
    spec_dir: str | None = None
    task_dir: str | None = None
