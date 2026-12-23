"""Executor de invocação isolada da CLI."""

import sys
from collections.abc import Callable, Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliIO, CliRouter
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class CliRunner(CliRunnerProtocol):
    """Executa uma invocação isolada da CLI compondo router, IO e error handler."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def __init__(
        self,
        *,
        mode: CliMode,
        router_factory: Callable[[], CliRouter],
        io_factory: Callable[[], CliIO],
        error_handler: CliBootstrapErrorHandlerProtocol,
        force_json_errors: bool = False,
    ) -> None:
        self._mode = mode
        self._router_factory = router_factory
        self._io_factory = io_factory
        self._error_handler = error_handler
        self._force_json_errors = force_json_errors

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def __call__(self, argv: Sequence[str] | None = None) -> int:
        return self._run(argv)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def _run(self, argv: Sequence[str] | None) -> int:
        args = self._resolve_argv(argv)
        as_json = self._resolve_as_json(args)
        io = self._io_factory()
        try:
            router = self._router_factory()
            return router.dispatch(self._mode, args, io=io)
        except Exception as exc:
            return self._error_handler(exc, mode=self._mode, as_json=as_json, io=io)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def _resolve_argv(self, argv: Sequence[str] | None) -> list[str]:
        return list(sys.argv[1:] if argv is None else argv)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
    def _resolve_as_json(self, args: Sequence[str]) -> bool:
        return self._force_json_errors or "--json" in args
