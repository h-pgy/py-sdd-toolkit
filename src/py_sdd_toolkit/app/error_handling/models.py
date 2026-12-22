from pydantic import BaseModel

from py_sdd_toolkit.app.error_handling.codes import ErrorCode


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ErrorViolation(BaseModel, frozen=True):
    """Violacao estruturada associada a um erro de execucao."""

    rule: str
    target: str
    detail: str


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ExecutionError(BaseModel, frozen=True):
    """DTO imutavel de erro estruturado da camada de aplicacao."""

    code: ErrorCode
    message: str
    violations: tuple[ErrorViolation, ...] = ()
    log_path: str | None = None
