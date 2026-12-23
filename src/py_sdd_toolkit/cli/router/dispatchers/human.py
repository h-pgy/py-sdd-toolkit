"""Dispatcher do modo humano da CLI."""

from collections.abc import Mapping, Sequence

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError, BlockedActionError
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol
from py_sdd_toolkit.cli.router.executor import CliActionExecutor
from py_sdd_toolkit.cli.router.models import HumanInvocation
from py_sdd_toolkit.cli.router.parsers.human import HumanArgvParser
from py_sdd_toolkit.cli.router.ports import CliModeDispatcherProtocol, CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StdinResolverProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class HumanModeDispatcher(CliModeDispatcherProtocol):
    """Despacha comandos do modo humano (texto e --json) via composição."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __init__(
        self,
        *,
        executor: CliActionExecutor,
        argv_parser: HumanArgvParser,
        stdin_resolver: StdinResolverProtocol[tuple[str, ...], Sequence[str]],
        human_emitter: CliResultEmitterProtocol,
        json_emitter: CliResultEmitterProtocol,
        bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None = None,
    ) -> None:
        self._executor = executor
        self._argv_parser = argv_parser
        self._stdin_resolver = stdin_resolver
        self._human_emitter = human_emitter
        self._json_emitter = json_emitter
        self._bindings: dict[str, CliCommandBindingProtocol[Sequence[str]]] = (
            dict(bindings) if bindings is not None else {}
        )

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        return self._dispatch(argv, io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _dispatch(self, argv: Sequence[str], io: CliIO) -> int:
        invocation = self._argv_parser(argv)
        emitter = self._select_emitter(invocation.as_json)
        try:
            return self._dispatch_invocation(invocation, emitter, io)
        except ApplicationError as exc:
            return emitter.emit_error(invocation.action or "cli", exc, io=io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _dispatch_invocation(
        self,
        invocation: HumanInvocation,
        emitter: CliResultEmitterProtocol,
        io: CliIO,
    ) -> int:
        action = self._require_action(invocation)
        resolved_args = self._stdin_resolver(invocation.args, io.stdin)
        binding = self._resolve_binding(action)
        result = self._executor(action, resolved_args, binding)
        renderer = self._resolve_renderer(invocation.as_json, binding)
        return emitter.emit_result(result, io=io, renderer=renderer)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _require_action(self, invocation: HumanInvocation) -> str:
        if not invocation.action:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message="Subcomando obrigatório não informado.",
            )
        return invocation.action

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _select_emitter(self, as_json: bool) -> CliResultEmitterProtocol:
        return self._json_emitter if as_json else self._human_emitter

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _resolve_renderer(
        self,
        as_json: bool,
        binding: CliCommandBindingProtocol[Sequence[str]],
    ) -> ResultFormatterProtocol | None:
        return None if as_json else binding.render

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _resolve_binding(self, action: str) -> CliCommandBindingProtocol[Sequence[str]]:
        return self._bindings.get(action) or CliHumanCommandBinding(action=action)
