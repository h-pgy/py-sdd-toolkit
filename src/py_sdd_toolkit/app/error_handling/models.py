from pydantic import BaseModel


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ErrorViolation(BaseModel):
    """Stub TDD para violacao estruturada."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ExecutionError(BaseModel):
    """Stub TDD para erro estruturado de execucao."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError
