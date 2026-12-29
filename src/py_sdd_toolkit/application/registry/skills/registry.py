# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_02_skill_registry/TASK.md
from collections.abc import Iterable

from py_sdd_toolkit.application.registry.skills.exceptions import (
    DuplicateSkillError,
    SkillNotFoundError,
)
from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor


class SkillRegistry:
    """Registro isolado por instancia das skills SDD disponiveis."""

    def __init__(self) -> None:
        self._skills: dict[str, SkillDescriptor] = {}

    @property
    def skills(self) -> tuple[SkillDescriptor, ...]:
        return tuple(self._skills.values())

    @skills.setter
    def skills(self, descriptors: Iterable[SkillDescriptor]) -> None:
        new_skills: dict[str, SkillDescriptor] = {}
        for descriptor in descriptors:
            if descriptor.name in new_skills:
                raise DuplicateSkillError(descriptor.name)
            new_skills[descriptor.name] = descriptor
        self._skills = new_skills

    def register(self, descriptor: SkillDescriptor) -> None:
        if descriptor.name in self._skills:
            raise DuplicateSkillError(descriptor.name)
        self._skills[descriptor.name] = descriptor

    def get(self, name: str) -> SkillDescriptor:
        try:
            return self._skills[name]
        except KeyError as exc:
            raise SkillNotFoundError(name) from exc

    def has(self, name: str) -> bool:
        return name in self._skills

    def validate_skill(self, skill: SkillDescriptor) -> None:
        if not self.has(skill.name):
            raise SkillNotFoundError(skill.name)
