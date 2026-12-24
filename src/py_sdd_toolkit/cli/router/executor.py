"""Pipeline comum de execução de ações da CLI."""

from typing import Any, TypeVar

from pydantic import BaseModel

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol

TInput = TypeVar("TInput")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliActionExecutor:
    """Executa o pipeline ActionRegistry -> binding -> ActionInputValidator -> orchestrator."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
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

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        return self._execute(action_name, raw_input, binding)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def input_schema(self, action_name: str) -> dict[str, Any]:
        return self._action_registry.input_schema(action_name)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/18_refactor_arquitetura_e_simplicidade/TASK.md  # noqa: E501
    def _execute(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        descriptor = self._action_registry.get(action_name)
        input_dto = self._build_input_dto(descriptor, raw_input, binding)
        return self._execute_action(descriptor, input_dto)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _build_input_dto(
        self,
        descriptor: ActionDescriptor,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> BaseModel:
        parsed_payload = binding.parse_args(raw_input)
        return self._input_validator(descriptor, parsed_payload)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _execute_action(
        self,
        descriptor: ActionDescriptor,
        input_dto: BaseModel,
    ) -> ResultProtocol[Any]:
        orchestrator = descriptor.orchestrator_factory(self._context)
        return orchestrator.execute(input_dto)
