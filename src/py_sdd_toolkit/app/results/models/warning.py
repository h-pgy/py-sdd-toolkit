"""Modelos de aviso (warning) da camada de resultados."""

from pydantic import BaseModel, ConfigDict


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
class WarningItem(BaseModel):
    """Aviso nao bloqueante emitido durante a execucao de uma acao."""

    model_config = ConfigDict(frozen=True)

    code: str
    message: str
    target: str | None = None
