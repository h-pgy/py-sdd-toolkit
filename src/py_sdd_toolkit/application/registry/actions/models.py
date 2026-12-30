# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Modelos de dados do submódulo de registro de ações."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Generic, TypeVar

from pydantic import BaseModel

if TYPE_CHECKING:
    from py_sdd_toolkit.application.base.composer import BaseComposer
    from py_sdd_toolkit.application.context import SharedContext
    from py_sdd_toolkit.application.results.execution import ExecutionResult
    from py_sdd_toolkit.application.state.base import AbstractState

TInput = TypeVar("TInput", bound=BaseModel)


@dataclass(frozen=True)
class ActionDescriptor(Generic[TInput]):
    """Descritor imutável de uma ação registrada no catálogo."""

    action: str
    description: str
    input_model: type[TInput]
    composer: type[BaseComposer[TInput, Any]]

    @property
    def required_states(self) -> tuple[type[AbstractState], ...]:
        """Estados em que a ação roda, lidos do caso de uso sem montá-lo. Só informa."""
        return self.composer.use_case.required_states

    def run(self, context: SharedContext, input_dto: TInput) -> ExecutionResult[Any]:
        """Monta o caso de uso com o contexto recebido e o executa. Erro sobe como está."""
        use_case = self.composer(context).build()
        return use_case.run(input_dto)
