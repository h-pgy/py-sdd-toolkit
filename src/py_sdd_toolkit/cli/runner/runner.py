# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_12_falha_ao_escrever_erro/TASK.md
"""Roteiro único de uma chamada da CLI."""

import sys
import traceback
from collections.abc import Callable, Mapping, Sequence
from typing import Any, TextIO

from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.application.enums import ResultStatus
from py_sdd_toolkit.application.error_handling.codes import ErrorCode
from py_sdd_toolkit.application.error_handling.exceptions import (
    ApplicationError,
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.application.registry.actions import ActionInputValidator, ActionRegistry
from py_sdd_toolkit.application.results.execution import ExecutionResult
from py_sdd_toolkit.cli.formatters import (
    HumanResultFormatter,
    JsonResultFormatter,
    ResultFormatterProtocol,
    build_error_result,
)
from py_sdd_toolkit.cli.models import CliIO, CliMode
from py_sdd_toolkit.cli.parser import (
    AgentArgvParser,
    AgentPayloadReader,
    CliAgentCommandBinding,
    CliHumanCommandBinding,
    HumanInvocation,
    parse_human_argv,
)
from py_sdd_toolkit.cli.runner.models import CliRequest
from py_sdd_toolkit.cli.utils import escape_non_ascii, resolve_exit_code


class CliRunner:
    """Conduz uma chamada da CLI, do `argv` à resposta."""

    def __init__(
        self,
        *,
        mode: CliMode,
        context_factory: Callable[[], SharedContext],
        io: CliIO,
        human_bindings: Mapping[str, CliHumanCommandBinding],
        agent_bindings: Mapping[str, CliAgentCommandBinding],
    ) -> None:
        self._mode = mode
        self._context_factory = context_factory
        self._io = io
        self._human_bindings = human_bindings
        self._agent_bindings = agent_bindings

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Atende a chamada e devolve o exit code. Sem `argv`, usa o do processo."""
        args = sys.argv[1:] if argv is None else argv
        match self._mode:
            case CliMode.HUMAN:  # sdd
                return self._run_human(args)
            case CliMode.AGENT:  # sdd_agent
                return self._run_agent(args)

    # O que é próprio de cada modo: como ler e como responder em caso de erro.

    def _run_human(self, argv: Sequence[str]) -> int:
        invocation = parse_human_argv(argv)
        json_formatter = JsonResultFormatter(mode=CliMode.HUMAN)
        return self._respond(
            lambda: self._read_human_request(invocation, json_formatter),
            unknown_command="cli",
            error_formatter=json_formatter if invocation.as_json else HumanResultFormatter(),
            error_stream=self._io.stdout if invocation.as_json else self._io.stderr,
        )

    def _run_agent(self, argv: Sequence[str]) -> int:
        json_formatter = JsonResultFormatter(mode=CliMode.AGENT)
        return self._respond(
            lambda: self._read_agent_request(argv, json_formatter),
            unknown_command="agent",
            error_formatter=json_formatter,
            error_stream=self._io.stdout,
        )

    def _read_human_request(
        self, invocation: HumanInvocation, json_formatter: ResultFormatterProtocol
    ) -> CliRequest:
        action = invocation.action
        if not action:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message="Subcomando obrigatório não informado.",
            )
        binding = self._human_bindings.get(action) or CliHumanCommandBinding(action=action)
        return CliRequest(
            command=action,
            read_payload=lambda: binding.parse_args(invocation.args),
            formatter=json_formatter if invocation.as_json else binding.render,
        )

    def _read_agent_request(
        self, argv: Sequence[str], json_formatter: ResultFormatterProtocol
    ) -> CliRequest:
        invocation = AgentArgvParser().parse(argv)
        action = invocation.action
        binding = self._agent_bindings.get(action) or CliAgentCommandBinding(action=action)
        payload_reader = AgentPayloadReader(self._io.stdin)
        return CliRequest(
            command=action,
            read_payload=lambda: binding.parse_args(payload_reader.read(invocation.raw_input)),
            formatter=json_formatter if invocation.wants_schema else binding.render,
            wants_schema=invocation.wants_schema,
        )

    # Passo comum aos dois modos.

    def _respond(
        self,
        read_request: Callable[[], CliRequest],
        *,
        unknown_command: str,
        error_formatter: ResultFormatterProtocol,
        error_stream: TextIO,
    ) -> int:
        """Executa o pedido e escreve a resposta. Só aqui uma exceção vira resposta."""
        registry: ActionRegistry | None = None
        request: CliRequest | None = None
        try:
            context = self._context_factory()
            registry = self._require_registry(context)
            request = read_request()
            result = self._execute(request, context, registry)
            return self._write(result, request.formatter, self._io.stdout)
        except Exception as exc:
            self._print_unexpected(exc)
            command = self._solve_command(registry, request, unknown_command)
            return self._write_error(command, exc, error_formatter, error_stream)

    def _require_registry(self, context: SharedContext) -> ActionRegistry:
        if context.action_registry is None:
            raise InternalApplicationError(
                message="SharedContext requer ActionRegistry configurado."
            )
        return context.action_registry

    def _execute(
        self, request: CliRequest, context: SharedContext, registry: ActionRegistry
    ) -> ExecutionResult[Any]:
        """O payload só é lido depois de a ação ser encontrada, e nunca em `schema`."""
        descriptor = registry.get(request.command)
        if request.wants_schema:
            return self._build_schema_result(request.command, registry)
        input_dto = ActionInputValidator()(descriptor, request.read_payload())
        return descriptor.run(context, input_dto)

    def _build_schema_result(
        self, command: str, registry: ActionRegistry
    ) -> ExecutionResult[dict[str, Any]]:
        return ExecutionResult[dict[str, Any]](
            status=ResultStatus.OK,
            action=command,
            data={"action": command, "json_schema": registry.input_schema(command)},
        )

    def _solve_command(
        self,
        registry: ActionRegistry | None,
        request: CliRequest | None,
        unknown_command: str,
    ) -> str:
        """Nome que o erro leva, conforme até onde a execução chegou."""
        if registry is None:
            return "bootstrap"  # o contexto não ficou pronto
        if request is None:
            return unknown_command  # argv sem comando válido
        return request.command

    def _print_unexpected(self, exc: Exception) -> None:
        """Traceback só do que ninguém previu: `ApplicationError` já traz código e mensagem."""
        if not isinstance(exc, ApplicationError):
            traceback.print_exception(exc, file=self._io.stderr)

    def _write_error(
        self, command: str, exc: Exception, formatter: ResultFormatterProtocol, stream: TextIO
    ) -> int:
        """Escreve a resposta de erro. Se ela não puder ser escrita, responde essa falha."""
        try:
            return self._write(build_error_result(command, exc), formatter, stream)
        except Exception as failure:
            self._print_unexpected(failure)
            result = build_error_result(command, failure)
            stream.write(f"{escape_non_ascii(formatter(result))}\n")
            return resolve_exit_code(result.status)

    def _write(
        self, result: ExecutionResult[Any], formatter: ResultFormatterProtocol, stream: TextIO
    ) -> int:
        stream.write(f"{formatter(result)}\n")
        return resolve_exit_code(result.status)
