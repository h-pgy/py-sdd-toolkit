"""Dispatcher do modo agente da CLI."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.models import (
    AgentActionInvocation,
    AgentInvocation,
    AgentSchemaRequest,
)
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol, CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StdinResolverProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentModeDispatcher(CliModeDispatcherProtocol):
    """Despacha comandos e consultas de JSON Schema no modo agente via composição."""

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
        self._executor = executor
        self._argv_parser = argv_parser
        self._stdin_resolver = stdin_resolver
        self._emitter = emitter
        self._bindings: dict[str, CliCommandBindingProtocol[str]] = (
            dict(bindings) if bindings is not None else {}
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        return self._dispatch(argv, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _dispatch(self, argv: Sequence[str], io: CliIO) -> int:
        invocation: AgentInvocation | None = None
        try:
            invocation = self._argv_parser(argv)
            return self._solve_invocation(invocation, io)
        except ApplicationError as exc:
            return self._emit_error(invocation, exc, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _solve_invocation(self, invocation: AgentInvocation, io: CliIO) -> int:
        if isinstance(invocation, AgentSchemaRequest):
            return self._dispatch_schema(invocation.action, io)
        return self._dispatch_action(invocation, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _dispatch_schema(self, action: str, io: CliIO) -> int:
        schema = self._executor.input_schema(action)
        result = ExecutionResultFactory.ok(
            action=action,
            data={"action": action, "json_schema": schema},
        )
        return self._emitter.emit_result(result, io=io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _dispatch_action(self, invocation: AgentActionInvocation, io: CliIO) -> int:
        raw_payload = self._stdin_resolver(invocation.raw_input, io.stdin)
        binding = self._resolve_binding(invocation.action)
        result = self._executor(invocation.action, raw_payload, binding)
        return self._emitter.emit_result(result, io=io, renderer=binding.render)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _emit_error(
        self,
        invocation: AgentInvocation | None,
        exc: ApplicationError,
        io: CliIO,
    ) -> int:
        action = invocation.action if invocation is not None else "agent"
        return self._emitter.emit_error(action, exc, io=io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _resolve_binding(self, action: str) -> CliCommandBindingProtocol[str]:
        return self._bindings.get(action) or CliAgentCommandBinding(action=action)
