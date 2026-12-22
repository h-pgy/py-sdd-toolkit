from enum import StrEnum
from types import MappingProxyType
from typing import Any

import pytest
from pydantic import ValidationError

import py_sdd_toolkit.app as app_pkg
import py_sdd_toolkit.app.results as results_pkg
import py_sdd_toolkit.app.results.models as results_models_pkg
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem


def test_warning_item_defaults_optional_target_and_enforces_immutability() -> None:
    default_warning = WarningItem(code="ROLLBACK_PARTIAL", message="Undo parcial detectado.")
    assert default_warning.code == "ROLLBACK_PARTIAL"
    assert default_warning.message == "Undo parcial detectado."
    assert default_warning.target is None
    assert default_warning.model_dump(mode="json") == {
        "code": "ROLLBACK_PARTIAL",
        "message": "Undo parcial detectado.",
        "target": None,
    }

    targeted_warning = WarningItem(
        code="STALE_FILE",
        message="Arquivo temporario preservado.",
        target="specs/proj_bootstrap/01_contratos_cli/SPEC.md",
    )
    assert targeted_warning.target == "specs/proj_bootstrap/01_contratos_cli/SPEC.md"
    assert targeted_warning.model_dump(mode="json") == {
        "code": "STALE_FILE",
        "message": "Arquivo temporario preservado.",
        "target": "specs/proj_bootstrap/01_contratos_cli/SPEC.md",
    }

    mutable_warning: Any = targeted_warning
    with pytest.raises(ValidationError):
        mutable_warning.message = "Alterado"


def test_action_actor_exposes_exact_canonical_members() -> None:
    assert issubclass(ActionActor, StrEnum)
    assert {member.name: member.value for member in ActionActor} == {
        "AGENT": "agent",
        "HUMAN": "human",
    }
    agent_str: str = ActionActor.AGENT
    human_str: str = ActionActor.HUMAN
    assert agent_str == "agent"
    assert human_str == "human"


def test_next_action_defaults_and_immutability_of_fields_and_params() -> None:
    minimal_action = NextAction(actor=ActionActor.AGENT, action="tdd")
    assert minimal_action.actor is ActionActor.AGENT
    assert minimal_action.action == "tdd"
    assert isinstance(minimal_action.params, MappingProxyType)
    assert dict(minimal_action.params) == {}
    assert minimal_action.skill is None
    assert minimal_action.is_external is False

    source_params: dict[str, Any] = {"task": "05_modelos_resultado", "strict": True}
    parameterized_action = NextAction(
        actor=ActionActor.AGENT,
        action="implement",
        params=source_params,
    )
    source_params["task"] = "mutated_outside"
    assert isinstance(parameterized_action.params, MappingProxyType)
    assert parameterized_action.params["task"] == "05_modelos_resultado"
    assert parameterized_action.params["strict"] is True

    mutable_params: Any = parameterized_action.params
    with pytest.raises(TypeError):
        mutable_params["task"] = "mutated_inside"

    mutable_action: Any = parameterized_action
    with pytest.raises(ValidationError):
        mutable_action.action = "review"


def test_next_action_accepts_optional_typed_skill_descriptor() -> None:
    skill = SkillDescriptor(name="sdd-tdd", description="Etapa de testes TDD (Red Phase)")
    with_skill = NextAction(
        actor=ActionActor.AGENT,
        action="tdd",
        skill=skill,
    )
    assert with_skill.skill == skill

    without_skill = NextAction(
        actor=ActionActor.HUMAN,
        action="approve",
        skill=None,
    )
    assert without_skill.skill is None

    with pytest.raises(ValidationError):
        NextAction.model_validate(
            {
                "actor": ActionActor.AGENT,
                "action": "tdd",
                "skill": "sdd-tdd",
            }
        )


def test_next_action_enforces_external_action_human_actor_invariant() -> None:
    human_external = NextAction(
        actor=ActionActor.HUMAN,
        action="git commit -m 'feat: task 05'",
        is_external=True,
    )
    assert human_external.actor is ActionActor.HUMAN
    assert human_external.is_external is True

    agent_internal = NextAction(
        actor=ActionActor.AGENT,
        action="implement",
        is_external=False,
    )
    assert agent_internal.actor is ActionActor.AGENT
    assert agent_internal.is_external is False

    human_internal = NextAction(
        actor=ActionActor.HUMAN,
        action="status",
        is_external=False,
    )
    assert human_internal.actor is ActionActor.HUMAN
    assert human_internal.is_external is False

    with pytest.raises(ValidationError):
        NextAction(
            actor=ActionActor.AGENT,
            action="git commit -m 'proibido'",
            is_external=True,
        )


def test_public_facades_export_result_models_and_next_action_serializes_to_json() -> None:
    expected_exports = {"ActionActor", "NextAction", "WarningItem"}

    assert set(results_models_pkg.__all__) == expected_exports
    assert expected_exports.issubset(set(results_pkg.__all__))
    assert "ResultStatus" in results_pkg.__all__
    assert expected_exports.issubset(set(app_pkg.__all__))

    for facade in (results_models_pkg, results_pkg, app_pkg):
        for symbol_name in expected_exports:
            assert hasattr(facade, symbol_name)

    skill = SkillDescriptor(name="sdd-implementation", description="Etapa de implementacao")
    action = NextAction(
        actor=ActionActor.AGENT,
        action="implement",
        params={"task": "05_modelos_resultado"},
        skill=skill,
        is_external=False,
    )
    assert action.model_dump(mode="json") == {
        "actor": "agent",
        "action": "implement",
        "params": {"task": "05_modelos_resultado"},
        "skill": {
            "name": "sdd-implementation",
            "description": "Etapa de implementacao",
        },
        "is_external": False,
    }
