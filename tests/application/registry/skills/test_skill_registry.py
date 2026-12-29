from typing import Any

import pytest
from pydantic import ValidationError

import py_sdd_toolkit.application as app_pkg
import py_sdd_toolkit.application.registry as registry_pkg
import py_sdd_toolkit.application.registry.skills as skills_pkg
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.registry.skills.exceptions import (
    DuplicateSkillError,
    SkillNotFoundError,
)
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.status import ResultStatus


def test_skill_descriptor_enforces_immutability_and_field_validation() -> None:
    descriptor = SkillDescriptor(name="sdd-tdd", description="Etapa de testes TDD.")

    assert descriptor.name == "sdd-tdd"
    assert descriptor.description == "Etapa de testes TDD."

    mutable_descriptor: Any = descriptor
    with pytest.raises(ValidationError):
        mutable_descriptor.name = "outro-nome"

    with pytest.raises(ValidationError):
        SkillDescriptor.model_validate({"name": "sdd-tdd"})

    with pytest.raises(ValidationError):
        SkillDescriptor.model_validate({"name": 123, "description": "Tipo invalido."})


def test_skill_exceptions_inherit_expected_hierarchy_and_codes() -> None:
    not_found = SkillNotFoundError("sdd-tdd")
    assert isinstance(not_found, BlockedActionError)
    assert not_found.status is ResultStatus.BLOCKED
    assert not_found.code is ErrorCode.INVALID_ARGUMENT
    assert "sdd-tdd" in not_found.message
    assert "sdd-tdd" in str(not_found)

    duplicate = DuplicateSkillError("sdd-planning")
    assert isinstance(duplicate, InternalApplicationError)
    assert duplicate.status is ResultStatus.ERROR
    assert duplicate.code is ErrorCode.INTERNAL_ERROR
    assert "sdd-planning" in duplicate.message
    assert "sdd-planning" in str(duplicate)


def test_skill_registry_registers_queries_lists_and_validates_skills() -> None:
    registry = SkillRegistry()
    tdd_skill = SkillDescriptor(name="sdd-tdd", description="Etapa de testes TDD.")
    impl_skill = SkillDescriptor(name="sdd-implementation", description="Etapa Green.")

    initial_skills = registry.skills
    assert initial_skills == ()
    assert registry.has("sdd-tdd") is False

    registry.register(tdd_skill)
    registry.register(impl_skill)

    assert registry.has("sdd-tdd") is True
    assert registry.has("sdd-implementation") is True
    assert registry.has("sdd-review") is False
    assert registry.get("sdd-tdd") == tdd_skill
    assert registry.get("sdd-implementation") == impl_skill
    assert isinstance(registry.skills, tuple)
    assert registry.skills == (tdd_skill, impl_skill)

    registry.validate_skill(tdd_skill)


def test_skill_registry_rejects_duplicate_registration_and_unknown_skills() -> None:
    registry = SkillRegistry()
    original = SkillDescriptor(name="sdd-tdd", description="Descricao original.")
    duplicate = SkillDescriptor(name="sdd-tdd", description="Descricao duplicada.")
    unknown = SkillDescriptor(name="skill-inexistente", description="Nao registrada.")

    registry.register(original)

    with pytest.raises(DuplicateSkillError):
        registry.register(duplicate)

    assert registry.get("sdd-tdd") == original

    with pytest.raises(SkillNotFoundError):
        registry.get("skill-inexistente")

    with pytest.raises(SkillNotFoundError):
        registry.validate_skill(unknown)


def test_skill_registry_batch_setter_replaces_atomically_and_rejects_duplicates() -> None:
    registry = SkillRegistry()
    ideation = SkillDescriptor(name="sdd-ideation", description="Etapa de ideacao.")
    tdd = SkillDescriptor(name="sdd-tdd", description="Etapa de testes TDD.")
    review = SkillDescriptor(name="sdd-review", description="Etapa de revisao.")
    tdd_dup = SkillDescriptor(name="sdd-tdd", description="Duplicata de TDD.")

    registry.register(ideation)
    registry.skills = (skill for skill in (tdd, review))

    assert registry.has("sdd-ideation") is False
    assert registry.skills == (tdd, review)

    with pytest.raises(DuplicateSkillError):
        registry.skills = [tdd, review, tdd_dup]

    assert registry.skills == (tdd, review)


def test_skill_registry_instances_are_isolated_and_public_facades_export_contracts() -> None:
    registry_a = SkillRegistry()
    registry_b = SkillRegistry()
    skill = SkillDescriptor(name="sdd-tdd", description="Etapa de testes TDD.")

    registry_a.register(skill)

    assert registry_b.skills == ()
    assert registry_b.has("sdd-tdd") is False

    expected_exports = {
        "SkillDescriptor",
        "SkillRegistry",
        "SkillNotFoundError",
        "DuplicateSkillError",
    }
    assert set(skills_pkg.__all__) == expected_exports
    assert expected_exports.issubset(set(registry_pkg.__all__))
    assert expected_exports.issubset(set(app_pkg.__all__))

    for facade in (skills_pkg, registry_pkg, app_pkg):
        for symbol_name in expected_exports:
            assert hasattr(facade, symbol_name)
