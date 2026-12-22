from __future__ import annotations


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class ApplicationError(Exception):
    """Stub TDD para excecao raiz da camada de aplicacao."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class BlockedActionError(ApplicationError):
    """Stub TDD para bloqueio de acao."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class CorruptedStateError(ApplicationError):
    """Stub TDD para estado corrompido."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
class InternalApplicationError(ApplicationError):
    """Stub TDD para erro interno da aplicacao."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        raise NotImplementedError
