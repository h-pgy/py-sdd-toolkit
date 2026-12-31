# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_16_bugfix_use_case_lifecycle/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_13_composer_repassa_contexto/TASK.md
"""Template base para execução determinística de casos de uso da camada application/."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, Generic, TypeVar, final

from py_sdd_toolkit.application.base.use_case.execution import UseCaseExecution
from py_sdd_toolkit.application.base.use_case.next_action import NextActionValidator
from py_sdd_toolkit.application.base.use_case.state_validator import StatePreconditionValidator
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.application.results.models.next_action import NextAction
from py_sdd_toolkit.application.state.base import AbstractState, NeutralState
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.protocols import StateValidatorPort

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseUseCase(ABC, Generic[TInput, TOutput]):
    """Template base para execução determinística de casos de uso da camada application/.

    Contrato para subclasses concretas:
    - Obrigatório implementar (enforced por ABC + mypy --strict):
      - `action` (`@property`): nome canônico da ação.
      - `_execute(input_dto, execution)`: lógica do caso de uso, executando passos atômicos
        via `execution.run_command(...)`.
    - Opcional sobrescrever (ganchos com padrão seguro):
      - `required_states`: pré-condições de estado (padrão `(NeutralState,)`).
      - `_resolve_context(input_dto)`: contexto do fluxo (padrão `WorkflowContext()`).
      - `_build_next_action(output)`: próximo passo sugerido (padrão `None`).
    - Não sobrescrever (`@final`):
      - `run(input_dto)` e `__call__(input_dto)`: protegem o ciclo de vida completo
        (validação de estado, rollback LIFO e validação de next_action). Só devolvem sucesso;
        o erro sobe.
    """

    required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)

    @property
    @abstractmethod
    def action(self) -> str: ...

    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None,
        action_registry: ActionRegistry | None,
        skill_registry: SkillRegistry | None,
        initial_state: AbstractState | None,
    ) -> None:
        self._initial_state = self._build_initial_state(initial_state)
        self._validate_state = self._build_state_precondition_validator(
            state_validator, self._initial_state
        )
        self._check_next_action = self._build_next_action_validator(
            action_registry, skill_registry
        )

    def _build_initial_state(self, initial_state: AbstractState | None) -> AbstractState:
        if initial_state is not None:
            return initial_state
        return NeutralState()

    def _build_state_precondition_validator(
        self,
        state_validator: StateValidatorPort | None,
        initial_state: AbstractState,
    ) -> StatePreconditionValidator:
        return StatePreconditionValidator(
            required_states=self.required_states,
            state_validator=state_validator,
            initial_state=initial_state,
        )

    def _build_next_action_validator(
        self,
        action_registry: ActionRegistry | None,
        skill_registry: SkillRegistry | None,
    ) -> NextActionValidator:
        return NextActionValidator(
            action_registry=action_registry,
            skill_registry=skill_registry,
        )

    def _resolve_context(self, input_dto: TInput) -> WorkflowContext:
        return WorkflowContext()

    def _build_next_action(self, output: TOutput) -> NextAction | None:
        return None

    @abstractmethod
    def _execute(self, input_dto: TInput, execution: UseCaseExecution) -> TOutput: ...

    @final
    def __call__(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        return self.run(input_dto)

    @final
    def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
        execution = UseCaseExecution(state=self._initial_state.to_snapshot())
        try:
            return self._run_steps(input_dto, execution)
        except (Exception, KeyboardInterrupt, SystemExit) as exc:
            execution.rollback()
            if isinstance(exc, ApplicationError):
                self._fill_error_from_execution(exc, execution)
            raise

    def _run_steps(
        self, input_dto: TInput, execution: UseCaseExecution
    ) -> ExecutionResult[TOutput]:
        execution.context = self._resolve_context(input_dto)
        execution.state = self._validate_state(
            execution.context, action=self.action, on_state_evaluated=execution.record_state
        )
        output = self._execute(input_dto, execution)
        next_action, warnings = self._check_next_action(self._build_next_action(output))
        return ExecutionResult[TOutput](
            status=ResultStatus.OK,
            action=self.action,
            data=output,
            warnings=(*execution.warnings, *warnings),
            next_action=next_action,
            context=execution.context,
            state=execution.state,
        )

    def _fill_error_from_execution(
        self, error: ApplicationError, execution: UseCaseExecution
    ) -> None:
        # Troca em vez de somar: a mesma exceção pode ser levantada em mais de uma execução.
        error.next_action, warnings = self._check_next_action(error.next_action)
        error.context = execution.context
        error.state = execution.state
        error.warnings = (*execution.warnings, *warnings)
