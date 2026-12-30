# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_10_contexto_e_container/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Configuração tipada e contexto compartilhado da camada de aplicação."""

from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.state.protocols import StateValidatorPort


class AppConfig(BaseModel):
    """Configuração tipada e imutável da aplicação."""

    model_config = ConfigDict(frozen=True)

    project_root: Path
    debug: bool = False


@dataclass(frozen=True)
class SharedContext:
    """Contexto compartilhado imutável entregue aos composers da camada application."""

    config: AppConfig
    state_validator: StateValidatorPort | None = None
    action_registry: ActionRegistry | None = None
    skill_registry: SkillRegistry | None = None
