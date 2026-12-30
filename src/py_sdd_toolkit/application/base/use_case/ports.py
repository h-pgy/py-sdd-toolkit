# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
"""Ports estruturais desacoplados para colaboradores de BaseUseCase."""

from typing import Protocol


class LoggerPort(Protocol):
    """Contrato estrutural mínimo de logging para BaseUseCase."""

    def warning(self, msg: object, *args: object) -> None: ...

    def exception(self, msg: object, *args: object) -> None: ...
