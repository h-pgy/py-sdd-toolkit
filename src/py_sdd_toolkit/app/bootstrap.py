"""Bootstrap agnóstico de interface da camada de aplicação."""

from pathlib import Path

from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class SharedContextFactory:
    """Fábrica de SharedContext isolado por invocação."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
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
