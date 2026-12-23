"""Pipeline comum de execução de ações da CLI."""

from typing import Any, TypeVar

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol

TInput = TypeVar("TInput")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliActionExecutor:
    """Stub mínimo de CliActionExecutor para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(
        self,
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
    ) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def input_schema(self, action_name: str) -> dict[str, Any]:
        raise NotImplementedError
