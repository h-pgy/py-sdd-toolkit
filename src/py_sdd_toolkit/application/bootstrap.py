# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Bootstrap agnóstico de interface da camada de aplicação."""

from pathlib import Path

from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry


class SharedContextFactory:
    """Fábrica de SharedContext isolado por invocação."""

    @staticmethod
    def create(
        *,
        project_root: Path | None = None,
        debug: bool = False,
    ) -> SharedContext:
        action_registry = ActionRegistry()
        skill_registry = SkillRegistry()
        return SharedContext(
            config=AppConfig(
                project_root=project_root or Path.cwd(),
                debug=debug,
            ),
            action_registry=action_registry,
            skill_registry=skill_registry,
        )


def build_shared_context(
    *, project_root: Path | None = None, debug: bool = False
) -> SharedContext:
    """Cria um SharedContext novo, com os seus próprios registros."""
    raise NotImplementedError
