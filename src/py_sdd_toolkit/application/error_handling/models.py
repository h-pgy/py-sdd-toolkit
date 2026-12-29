# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_01_gestao_de_erros/TASK.md
from pydantic import BaseModel

from py_sdd_toolkit.application.error_handling.codes import ErrorCode


class ErrorViolation(BaseModel, frozen=True):
    """Violacao estruturada associada a um erro de execucao."""

    rule: str
    target: str
    detail: str


class ExecutionError(BaseModel, frozen=True):
    """DTO imutavel de erro estruturado da camada de aplicacao."""

    code: ErrorCode
    message: str
    violations: tuple[ErrorViolation, ...] = ()
    log_path: str | None = None
