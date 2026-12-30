# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_18_refactor_arquitetura_e_simplicidade/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
"""Pipeline comum de execução de ações da CLI."""

from typing import Any, TypeVar

from pydantic import BaseModel

from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol

TInput = TypeVar("TInput")


class CliActionExecutor:
    """Executa o pipeline ActionRegistry -> binding -> ActionInputValidator -> orchestrator."""

    def __init__(
        self,
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
    ) -> None:
        self._context = context
        self._action_registry = action_registry
        self._input_validator = input_validator or ActionInputValidator()

    def __call__(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ExecutionResult[Any]:
        return self._execute(action_name, raw_input, binding)

    def input_schema(self, action_name: str) -> dict[str, Any]:
        return self._action_registry.input_schema(action_name)

    def _execute(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ExecutionResult[Any]:
        descriptor = self._action_registry.get(action_name)
        input_dto = self._build_input_dto(descriptor, raw_input, binding)
        return self._execute_action(descriptor, input_dto)

    def _build_input_dto(
        self,
        descriptor: ActionDescriptor[BaseModel],
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> BaseModel:
        parsed_payload = binding.parse_args(raw_input)
        return self._input_validator(descriptor, parsed_payload)

    def _execute_action(
        self,
        descriptor: ActionDescriptor[BaseModel],
        input_dto: BaseModel,
    ) -> ExecutionResult[Any]:
        orchestrator = descriptor.orchestrator_factory(self._context)
        return orchestrator.execute(input_dto)
