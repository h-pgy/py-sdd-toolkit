# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_12_cli_router/TASK.md
"""Resolvedor de stdin por repasse (identidade) para modos que não consomem stdin."""

from typing import TypeVar

from py_sdd_toolkit.cli.router.streams.ports import StdinPort, StdinResolverProtocol

T = TypeVar("T")


class PassthroughStdinResolver(StdinResolverProtocol[T, T]):
    """Repassa a entrada recebida inalterada sem consultar o stream stdin."""

    def __call__(self, raw_input: T, stdin: StdinPort) -> T:
        return self._passthrough(raw_input)

    def _passthrough(self, raw_input: T) -> T:
        return raw_input
