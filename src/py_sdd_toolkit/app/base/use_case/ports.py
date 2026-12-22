"""Ports estruturais desacoplados para colaboradores de BaseUseCase."""

from typing import Protocol

from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor
from py_sdd_toolkit.app.results.models.next_action import NextAction


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class LoggerPort(Protocol):
    """Contrato estrutural mínimo de logging para BaseUseCase."""

    def warning(self, msg: object, *args: object) -> None: ...

    def exception(self, msg: object, *args: object) -> None: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class NextActionValidatorPort(Protocol):
    """Contrato estrutural para validação de ações sugeridas em NextAction."""

    def validate_next_action(self, next_action: NextAction) -> None: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class SkillValidatorPort(Protocol):
    """Contrato estrutural para validação de skills referenciadas em NextAction."""

    def validate_skill(self, skill: SkillDescriptor) -> None: ...
