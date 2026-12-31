# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_13_main_composition_root/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Executor de invocação isolada da CLI."""

import sys
from collections.abc import Callable, Mapping, Sequence

from py_sdd_toolkit.application.context import SharedContext
from py_sdd_toolkit.cli.models import CliIO, CliMode
from py_sdd_toolkit.cli.parser.models import CliAgentCommandBinding, CliHumanCommandBinding
from py_sdd_toolkit.cli.router import CliIO as OldCliIO
from py_sdd_toolkit.cli.router import CliRouter
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)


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
        raise NotImplementedError


class _OldCliRunner(CliRunnerProtocol):
    """Roteiro antigo, que atende a `main` até a implementação da task apagá-lo."""

    def __init__(
        self,
        *,
        mode: CliMode,
        router_factory: Callable[[], CliRouter],
        io_factory: Callable[[], OldCliIO],
        error_handler: CliBootstrapErrorHandlerProtocol,
        force_json_errors: bool = False,
    ) -> None:
        self._mode = mode
        self._router_factory = router_factory
        self._io_factory = io_factory
        self._error_handler = error_handler
        self._force_json_errors = force_json_errors

    def __call__(self, argv: Sequence[str] | None = None) -> int:
        return self._run(argv)

    def _run(self, argv: Sequence[str] | None) -> int:
        args = self._resolve_argv(argv)
        as_json = self._resolve_as_json(args)
        io = self._io_factory()
        try:
            router = self._router_factory()
            return router.dispatch(self._mode, args, io=io)
        except Exception as exc:
            return self._error_handler(exc, mode=self._mode, as_json=as_json, io=io)

    def _resolve_argv(self, argv: Sequence[str] | None) -> list[str]:
        return list(sys.argv[1:] if argv is None else argv)

    def _resolve_as_json(self, args: Sequence[str]) -> bool:
        return self._force_json_errors or "--json" in args
