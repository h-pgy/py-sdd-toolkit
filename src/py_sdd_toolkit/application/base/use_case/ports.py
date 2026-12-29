# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
"""Ports estruturais desacoplados para colaboradores de BaseUseCase."""

from typing import Protocol

from py_sdd_toolkit.application.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.application.results.models.next_action import NextAction


class LoggerPort(Protocol):
    """Contrato estrutural mínimo de logging para BaseUseCase."""

    def warning(self, msg: object, *args: object) -> None: ...

    def exception(self, msg: object, *args: object) -> None: ...


class NextActionValidatorPort(Protocol):
    """Contrato estrutural para validação de ações sugeridas em NextAction."""

    def validate_next_action(self, next_action: NextAction) -> None: ...


class SkillValidatorPort(Protocol):
    """Contrato estrutural para validação de skills referenciadas em NextAction."""

    def validate_skill(self, skill: SkillDescriptor) -> None: ...
