from typing import Any

import pytest
from pydantic import BaseModel

from py_sdd_toolkit.application.base.composer import BaseComposer
from py_sdd_toolkit.application.base.use_case.base import BaseUseCase
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.application.results.models.warning import WarningItem

_KNOWN_SKILL = SkillDescriptor(name="sdd-review", description="Etapa de revisão.")
_UNKNOWN_SKILL = SkillDescriptor(name="sdd-ausente", description="Skill não registrada.")

_ACTION_WARNING = WarningItem(
    code="NEXT_ACTION_UNREGISTERED",
    message="Próxima ação omitida: a ação 'ausente' não está registrada.",
    target="ausente",
)
_SKILL_WARNING = WarningItem(
    code="NEXT_ACTION_UNREGISTERED",
    message="Próxima ação omitida: a skill 'sdd-ausente' não está registrada.",
    target="sdd-ausente",
)


def _agent_action(action: str, skill: SkillDescriptor | None = None) -> NextAction:
    return NextAction(actor=ActionActor.AGENT, action=action, skill=skill)


class _UnusedComposer(BaseComposer[Any, Any]):
    use_case = BaseUseCase

    def build(self) -> BaseUseCase[Any, Any]:
        raise NotImplementedError


@pytest.fixture
def action_registry() -> ActionRegistry:
    registry = ActionRegistry()
    registry.register(
        ActionDescriptor(
            action="review",
            description="Ação de teste.",
            input_model=BaseModel,
            composer=_UnusedComposer,
        )
    )
    return registry


@pytest.fixture
def skill_registry() -> SkillRegistry:
    registry = SkillRegistry()
    registry.register(_KNOWN_SKILL)
    return registry


@pytest.fixture
def validator(
    action_registry: ActionRegistry, skill_registry: SkillRegistry
) -> NextActionValidator:
    return NextActionValidator(action_registry=action_registry, skill_registry=skill_registry)


def test_no_next_action_returns_nothing_to_warn(validator: NextActionValidator) -> None:
    assert validator(None) == (None, ())


@pytest.mark.parametrize(
    "next_action",
    [
        pytest.param(_agent_action("review"), id="sem_skill"),
        pytest.param(_agent_action("review", _KNOWN_SKILL), id="com_skill"),
    ],
)
def test_registered_next_action_is_kept(
    validator: NextActionValidator, next_action: NextAction
) -> None:
    assert validator(next_action) == (next_action, ())


@pytest.mark.parametrize(
    ("has_actions", "has_skills", "next_action"),
    [
        pytest.param(False, False, _agent_action("ausente", _UNKNOWN_SKILL), id="nenhum"),
        pytest.param(True, False, _agent_action("review", _UNKNOWN_SKILL), id="so_acoes"),
        pytest.param(False, True, _agent_action("ausente", _KNOWN_SKILL), id="so_skills"),
    ],
)
def test_missing_registry_skips_its_check(
    action_registry: ActionRegistry,
    skill_registry: SkillRegistry,
    has_actions: bool,
    has_skills: bool,
    next_action: NextAction,
) -> None:
    validator = NextActionValidator(
        action_registry=action_registry if has_actions else None,
        skill_registry=skill_registry if has_skills else None,
    )

    assert validator(next_action) == (next_action, ())


@pytest.mark.parametrize(
    ("next_action", "warning"),
    [
        pytest.param(_agent_action("ausente", _KNOWN_SKILL), _ACTION_WARNING, id="acao"),
        pytest.param(_agent_action("review", _UNKNOWN_SKILL), _SKILL_WARNING, id="skill"),
    ],
)
def test_unregistered_item_drops_next_action_with_warning(
    validator: NextActionValidator, next_action: NextAction, warning: WarningItem
) -> None:
    assert validator(next_action) == (None, (warning,))


def test_unregistered_action_and_skill_warn_in_order(validator: NextActionValidator) -> None:
    next_action = _agent_action("ausente", _UNKNOWN_SKILL)

    assert validator(next_action) == (None, (_ACTION_WARNING, _SKILL_WARNING))


def test_external_action_is_not_looked_up(validator: NextActionValidator) -> None:
    next_action = NextAction(actor=ActionActor.HUMAN, action="git commit", is_external=True)

    assert validator(next_action) == (next_action, ())
