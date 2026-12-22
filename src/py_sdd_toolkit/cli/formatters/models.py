"""Contratos e modelos dos formatadores da camada CLI (stubs TDD)."""

from typing import Any, Protocol

from pydantic import BaseModel

from py_sdd_toolkit.app.results.protocol import ResultProtocol

SCHEMA_VERSION = ""


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class ResultFormatterProtocol(Protocol):
    """Protocolo de formatador de resultados da CLI."""

    def __call__(self, result: ResultProtocol[Any]) -> str: ...


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class FormattedNextAction(BaseModel):
    """Stub de próxima ação formatada para a CLI."""

    actor: str = ""
    command: str = ""
    skill: str | None = None


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
class JsonEnvelope(BaseModel):
    """Stub de envelope JSON ACI da CLI."""

    schema_version: str = SCHEMA_VERSION
