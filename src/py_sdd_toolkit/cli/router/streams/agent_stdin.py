"""Resolvedor de payload do modo agente (--input -> pipe não-TTY -> '{}')."""

from py_sdd_toolkit.cli.router.streams.ports import StdinPort, StdinResolverProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentStdinResolver(StdinResolverProtocol[str | None, str]):
    """Stub mínimo de AgentStdinResolver para fase Red."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, raw_input: str | None, stdin: StdinPort) -> str:
        raise NotImplementedError
