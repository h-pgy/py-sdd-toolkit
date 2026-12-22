"""Colaborador callable para validacao de NextAction contra registries."""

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
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __call__(self, next_action: NextAction | None) -> NextAction | None:
        raise NotImplementedError
