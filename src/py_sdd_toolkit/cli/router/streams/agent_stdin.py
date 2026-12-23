"""Resolvedor de payload do modo agente (--input -> pipe não-TTY -> '{}')."""

from py_sdd_toolkit.cli.router.streams.ports import StdinPort, StdinResolverProtocol


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
class AgentStdinResolver(StdinResolverProtocol[str | None, str]):
    """Resolve payload JSON no modo agente priorizando --input, pipe não-TTY e fallback '{}'."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def __call__(self, raw_input: str | None, stdin: StdinPort) -> str:
        return self._resolve(raw_input, stdin)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
    def _resolve(self, raw_input: str | None, stdin: StdinPort) -> str:
        if raw_input is not None:
            return raw_input
        if stdin.isatty():
            return "{}"
        piped = stdin.read()
        if not piped.strip():
            return "{}"
        return piped
