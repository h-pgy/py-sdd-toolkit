"""Contratos e modelos dos formatadores da camada CLI."""

from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

SCHEMA_VERSION = "1.0"


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class ResultFormatterProtocol(Protocol):
    """Protocolo estrutural de formatador de resultados da CLI."""

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
    def __call__(self, result: ResultProtocol[Any]) -> str: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class FormattedNextAction(BaseModel):
    """Representação serializável de uma próxima ação formatada para a CLI."""

    model_config = ConfigDict(frozen=True)

    actor: str
    command: str
    skill: str | None = None


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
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
