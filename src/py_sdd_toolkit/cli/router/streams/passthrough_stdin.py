"""Resolvedor de stdin por repasse (identidade) para modos que não consomem stdin."""

from typing import TypeVar

from py_sdd_toolkit.cli.router.streams.ports import StdinPort, StdinResolverProtocol

T = TypeVar("T")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class PassthroughStdinResolver(StdinResolverProtocol[T, T]):
    """Repassa a entrada recebida inalterada sem consultar o stream stdin."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, raw_input: T, stdin: StdinPort) -> T:
        return self._passthrough(raw_input)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _passthrough(self, raw_input: T) -> T:
        return raw_input
