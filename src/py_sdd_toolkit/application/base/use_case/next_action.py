# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
"""Colaborador callable que verifica se a NextAction sugerida está registrada."""

from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem


class NextActionValidator:
    """Omite a NextAction com ação ou skill não registrada e devolve um aviso por item."""

    def __init__(
        self,
        *,
        action_registry: ActionRegistry | None = None,
        skill_registry: SkillRegistry | None = None,
    ) -> None:
        self._action_registry = action_registry
        self._skill_registry = skill_registry

    def __call__(
        self, next_action: NextAction | None
    ) -> tuple[NextAction | None, tuple[WarningItem, ...]]:
        if next_action is None:
            return None, ()
        warnings = self._find_unregistered(next_action)
        return (None if warnings else next_action), warnings

    def _find_unregistered(self, next_action: NextAction) -> tuple[WarningItem, ...]:
        checks = (self._check_action(next_action), self._check_skill(next_action.skill))
        return tuple(warning for warning in checks if warning is not None)

    def _check_action(self, next_action: NextAction) -> WarningItem | None:
        if self._action_registry is None or next_action.is_external:
            return None
        if self._action_registry.has(next_action.action):
            return None
        return self._build_warning("ação", next_action.action)

    def _check_skill(self, skill: SkillDescriptor | None) -> WarningItem | None:
        if self._skill_registry is None or skill is None:
            return None
        if self._skill_registry.has(skill.name):
            return None
        return self._build_warning("skill", skill.name)

    def _build_warning(self, kind: str, name: str) -> WarningItem:
        return WarningItem(
            code="NEXT_ACTION_UNREGISTERED",
            message=f"Próxima ação omitida: a {kind} '{name}' não está registrada.",
            target=name,
        )
