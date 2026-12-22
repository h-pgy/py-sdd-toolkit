"""Colaborador callable para validação de NextAction contra registries."""

from py_sdd_toolkit.app.base.use_case.ports import NextActionValidatorPort, SkillValidatorPort
from py_sdd_toolkit.app.results.models.next_action import NextAction


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class NextActionValidator:
    """Valida NextAction contra action_registry e skill_registry quando configurados."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(
        self,
        *,
        action_registry: NextActionValidatorPort | None = None,
        skill_registry: SkillValidatorPort | None = None,
    ) -> None:
        self._action_registry = action_registry
        self._skill_registry = skill_registry

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(self, next_action: NextAction | None) -> NextAction | None:
        if next_action is None:
            return None
        if self._action_registry is not None:
            self._action_registry.validate_next_action(next_action)
        if next_action.skill is not None and self._skill_registry is not None:
            self._skill_registry.validate_skill(next_action.skill)
        return next_action
