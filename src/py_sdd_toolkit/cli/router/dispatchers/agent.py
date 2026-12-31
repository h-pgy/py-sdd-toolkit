# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_04_resposta_de_erro_unica/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Dispatcher do modo agente da CLI."""

from collections.abc import Mapping, Sequence
from typing import Any

from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.results.execution import ExecutionResult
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
from py_sdd_toolkit.cli.router.streams.agent_stdin import AgentStdinResolver
from py_sdd_toolkit.cli.router.streams.models import CliIO


class AgentModeDispatcher(CliModeDispatcherProtocol):
    """Despacha comandos e consultas de JSON Schema no modo agente via composição."""

    def __init__(
        self,
        *,
        executor: CliActionExecutor,
        emitter: CliResultEmitterProtocol,
        bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> None:
        self._executor = executor
        self._argv_parser = AgentArgvParser()
        self._stdin_resolver = AgentStdinResolver()
        self._emitter = emitter
        self._bindings: dict[str, CliCommandBindingProtocol[str]] = (
            dict(bindings) if bindings is not None else {}
        )

    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        return self._dispatch(argv, io)

    def _dispatch(self, argv: Sequence[str], io: CliIO) -> int:
        invocation: AgentInvocation | None = None
        try:
            invocation = self._argv_parser(argv)
            return self._solve_invocation(invocation, io)
        except Exception as exc:
            return self._emit_error(invocation, exc, io)

    def _solve_invocation(self, invocation: AgentInvocation, io: CliIO) -> int:
        if isinstance(invocation, AgentSchemaRequest):
            return self._dispatch_schema(invocation.action, io)
        return self._dispatch_action(invocation, io)

    def _dispatch_schema(self, action: str, io: CliIO) -> int:
        schema = self._executor.input_schema(action)
        result = ExecutionResult[dict[str, Any]](
            status=ResultStatus.OK,
            action=action,
            data={"action": action, "json_schema": schema},
        )
        return self._emitter.emit_result(result, io=io)

    def _dispatch_action(self, invocation: AgentActionInvocation, io: CliIO) -> int:
        raw_payload = self._stdin_resolver(invocation.raw_input, io.stdin)
        binding = self._resolve_binding(invocation.action)
        result = self._executor(invocation.action, raw_payload, binding)
        return self._emitter.emit_result(result, io=io, renderer=binding.render)

    def _emit_error(
        self,
        invocation: AgentInvocation | None,
        exc: Exception,
        io: CliIO,
    ) -> int:
        action = invocation.action if invocation is not None else "agent"
        return self._emitter.emit_error(action, exc, io=io)

    def _resolve_binding(self, action: str) -> CliCommandBindingProtocol[str]:
        return self._bindings.get(action) or CliAgentCommandBinding(action=action)
