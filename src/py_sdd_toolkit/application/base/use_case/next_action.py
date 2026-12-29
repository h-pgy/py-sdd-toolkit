# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
"""Colaborador callable para validação de NextAction contra registries."""

from py_sdd_toolkit.application.base.use_case.ports import (
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem


class NextActionValidator:
    """Valida NextAction contra action_registry e skill_registry quando configurados."""

    def __init__(
        self,
        *,
        action_registry: NextActionValidatorPort | None = None,
        skill_registry: SkillValidatorPort | None = None,
    ) -> None:
        self._action_registry = action_registry
        self._skill_registry = skill_registry

    def __call__(
        self, next_action: NextAction | None
    ) -> tuple[NextAction | None, tuple[WarningItem, ...]]:
        if next_action is None:
            return None
        if self._action_registry is not None:
            self._action_registry.validate_next_action(next_action)
        if next_action.skill is not None and self._skill_registry is not None:
            self._skill_registry.validate_skill(next_action.skill)
        return next_action
