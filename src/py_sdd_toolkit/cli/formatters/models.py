# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_11_cli_models_e_formatter/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_07_erro_sobe_do_caso_de_uso/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_10_roteiro_unico_da_cli/TASK.md
"""Modelos dos formatadores da camada CLI."""

from typing import Any

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.application.error_handling.models import ExecutionError
from py_sdd_toolkit.application.results.models.warning import WarningItem
from py_sdd_toolkit.application.state.models.context import WorkflowContext
from py_sdd_toolkit.application.state.models.snapshot import StateSnapshot

SCHEMA_VERSION = "1.0"


class FormattedNextAction(BaseModel):
    """Representação serializável de uma próxima ação formatada para a CLI."""

    model_config = ConfigDict(frozen=True)

    actor: str
    command: str
    skill: str | None = None


class JsonEnvelope(BaseModel):
    """Envelope JSON canônico (10 chaves fixas) do contrato ACI da CLI."""

    model_config = ConfigDict(frozen=True)

    schema_version: str = SCHEMA_VERSION
    status: str
    exit_code: int
    command: str
    context: WorkflowContext
    state: StateSnapshot
    data: Any = None
    warnings: tuple[WarningItem, ...] = ()
    error: ExecutionError | None = None
    next_action: FormattedNextAction | None = None
