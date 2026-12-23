"""Dispatcher do modo agente da CLI."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol, CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StdinResolverProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentModeDispatcher(CliModeDispatcherProtocol):
    """Stub mínimo de AgentModeDispatcher para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(
        self,
        *,
        executor: CliActionExecutor,
        argv_parser: AgentArgvParser,
        stdin_resolver: StdinResolverProtocol[str | None, str],
        emitter: CliResultEmitterProtocol,
        bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> None:
        raise NotImplementedError

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        raise NotImplementedError
