"""Fábrica do grafo padrão de CliRouter."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.router.dispatchers.agent import AgentModeDispatcher
from py_sdd_toolkit.cli.router.dispatchers.human import HumanModeDispatcher
from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.parsers.agent import AgentArgvParser
from py_sdd_toolkit.cli.router.parsers.human import HumanArgvParser
from py_sdd_toolkit.cli.router.router import CliRouter
from py_sdd_toolkit.cli.router.streams.agent_stdin import AgentStdinResolver
from py_sdd_toolkit.cli.router.streams.passthrough_stdin import PassthroughStdinResolver
from py_sdd_toolkit.cli.router.streams.stderr_writer import StderrWriter
from py_sdd_toolkit.cli.router.streams.stdout_writer import StdoutWriter


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class CliRouterFactory:
    """Constrói o grafo padrão de CliRouter compartilhando contexto e ActionRegistry."""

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
        executor = CliActionExecutor(
            context=context,
            action_registry=action_registry,
            input_validator=input_validator,
        )
        stdout_writer = StdoutWriter()
        stderr_writer = StderrWriter()

        human_dispatcher = CliRouterFactory._build_human_dispatcher(
            executor=executor,
            stdout_writer=stdout_writer,
            stderr_writer=stderr_writer,
            bindings=human_bindings,
        )
        agent_dispatcher = CliRouterFactory._build_agent_dispatcher(
            executor=executor,
            stdout_writer=stdout_writer,
            bindings=agent_bindings,
        )
        return CliRouter(
            dispatchers={
                CliMode.HUMAN: human_dispatcher,
                CliMode.AGENT: agent_dispatcher,
            }
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @staticmethod
    def _build_human_dispatcher(
        *,
        executor: CliActionExecutor,
        stdout_writer: StdoutWriter,
        stderr_writer: StderrWriter,
        bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None,
    ) -> HumanModeDispatcher:
        human_formatter = HumanResultFormatter()
        human_json_formatter = JsonResultFormatter(mode=CliMode.HUMAN)
        return HumanModeDispatcher(
            executor=executor,
            argv_parser=HumanArgvParser(),
            stdin_resolver=PassthroughStdinResolver[tuple[str, ...]](),
            human_emitter=CliResultEmitter(
                default_formatter=human_formatter,
                error_formatter=human_formatter,
                result_writer=stdout_writer,
                error_writer=stderr_writer,
            ),
            json_emitter=CliResultEmitter(
                default_formatter=human_json_formatter,
                error_formatter=human_json_formatter,
                result_writer=stdout_writer,
                error_writer=stdout_writer,
            ),
            bindings=bindings,
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    @staticmethod
    def _build_agent_dispatcher(
        *,
        executor: CliActionExecutor,
        stdout_writer: StdoutWriter,
        bindings: Mapping[str, CliCommandBindingProtocol[str]] | None,
    ) -> AgentModeDispatcher:
        agent_json_formatter = JsonResultFormatter(mode=CliMode.AGENT)
        return AgentModeDispatcher(
            executor=executor,
            argv_parser=AgentArgvParser(),
            stdin_resolver=AgentStdinResolver(),
            emitter=CliResultEmitter(
                default_formatter=agent_json_formatter,
                error_formatter=agent_json_formatter,
                result_writer=stdout_writer,
                error_writer=stdout_writer,
            ),
            bindings=bindings,
        )
