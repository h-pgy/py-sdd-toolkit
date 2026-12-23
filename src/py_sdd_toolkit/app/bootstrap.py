"""Bootstrap agnostico de interface da camada de aplicacao."""

from pathlib import Path

from py_sdd_toolkit.app.context import SharedContext


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
class SharedContextFactory:
    """Fabrica de SharedContext isolado por invocacao."""

    @staticmethod
    def create(
        *,
        project_root: Path | None = None,
        debug: bool = False,
    ) -> SharedContext:
        raise NotImplementedError
