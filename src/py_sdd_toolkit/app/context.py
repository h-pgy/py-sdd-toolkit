"""Configuração tipada e contexto compartilhado da camada de aplicação."""

from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.state.ports import StateValidatorPort


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
class AppConfig(BaseModel):
    """Configuração tipada e imutável da aplicação."""

    model_config = ConfigDict(frozen=True)

    project_root: Path
    debug: bool = False


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
@dataclass(frozen=True)
class SharedContext:
    """Contexto compartilhado imutável injetado nos containers da camada app."""

    config: AppConfig
    state_validator: StateValidatorPort | None = None
    action_registry: ActionRegistry | None = None
    skill_registry: SkillRegistry | None = None
