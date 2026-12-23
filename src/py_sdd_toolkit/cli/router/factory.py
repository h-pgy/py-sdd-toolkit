"""Fábrica do grafo padrão de CliRouter."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.router.router import CliRouter


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliRouterFactory:
    """Stub mínimo de CliRouterFactory para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @staticmethod
    def create(
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
        human_bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None = None,
        agent_bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> CliRouter:
        raise NotImplementedError
