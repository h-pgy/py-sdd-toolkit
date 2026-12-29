# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_05_modelos_resultado/TASK.md
"""Modelos de aviso (warning) da camada de resultados."""

from pydantic import BaseModel, ConfigDict


class WarningItem(BaseModel):
    """Aviso nao bloqueante emitido durante a execucao de uma acao."""

    model_config = ConfigDict(frozen=True)

    code: str
    message: str
    target: str | None = None
