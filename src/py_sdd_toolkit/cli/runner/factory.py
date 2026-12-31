# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_08_composer_e_registro/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Fábrica composicional de CliRunner por modo CLI."""

from collections.abc import Callable, Mapping
from types import MappingProxyType

from py_sdd_toolkit.application.bootstrap import build_shared_context
from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.models import CliAgentCommandBinding, CliHumanCommandBinding
from py_sdd_toolkit.cli.router import CliRouter, CliRouterFactory
from py_sdd_toolkit.cli.runner.error_handler import CliBootstrapErrorHandler
from py_sdd_toolkit.cli.runner.io_factories import DEFAULT_MODE_SPECS
from py_sdd_toolkit.cli.runner.models import CliModeSpec
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)
from py_sdd_toolkit.cli.runner.runner import CliRunner, _OldCliRunner

HUMAN_BINDINGS: Mapping[str, CliHumanCommandBinding] = MappingProxyType({})
AGENT_BINDINGS: Mapping[str, CliAgentCommandBinding] = MappingProxyType({})


def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = HUMAN_BINDINGS,
    agent_bindings: Mapping[str, CliAgentCommandBinding] = AGENT_BINDINGS,
) -> CliRunner:
    """Monta o `CliRunner` de um modo com os streams do processo."""
    raise NotImplementedError


class CliRunnerFactory:
    """Monta instâncias de CliRunner a partir de um registry imutável por modo."""

    def __init__(
        self,
        *,
        mode_specs: Mapping[CliMode, CliModeSpec] | None = None,
        context_factory: Callable[[], SharedContext] | None = None,
        router_factory: Callable[[], CliRouter] | None = None,
        error_handler: CliBootstrapErrorHandlerProtocol | None = None,
    ) -> None:
        self._mode_specs: Mapping[CliMode, CliModeSpec] = MappingProxyType(
            dict(DEFAULT_MODE_SPECS if mode_specs is None else mode_specs)
        )
        self._context_factory = context_factory or build_shared_context
        self._router_factory = router_factory or self._build_default_router
        self._error_handler = error_handler or CliBootstrapErrorHandler()

    def create(self, mode: CliMode) -> CliRunnerProtocol:
        spec = self._mode_specs.get(mode)
        if spec is None:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Modo CLI não suportado: {mode.value}.",
            )
        return _OldCliRunner(
            mode=mode,
            router_factory=self._router_factory,
            io_factory=spec.io_factory,
            error_handler=self._error_handler,
            force_json_errors=spec.force_json_errors,
        )

    def _build_default_router(self) -> CliRouter:
        context = self._context_factory()
        if context.action_registry is None:
            raise InternalApplicationError(
                message="SharedContext requer ActionRegistry configurado.",
            )
        return CliRouterFactory.create(
            context=context,
            action_registry=context.action_registry,
            input_validator=ActionInputValidator(),
        )
