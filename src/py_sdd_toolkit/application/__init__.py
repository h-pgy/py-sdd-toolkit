# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_05_proxima_acao_tolerante/TASK.md
# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_06_execucao_sem_estado/TASK.md
"""Camada de aplicacao do py-sdd-toolkit."""

from py_sdd_toolkit.application.base import (
    BaseContainer,
    BaseOrchestrator,
    BaseUseCase,
    LoggerPort,
)
from py_sdd_toolkit.application.bootstrap import SharedContextFactory
from py_sdd_toolkit.application.commands import (
    BaseCommand,
    IrreversibleCommand,
    IrreversibleCommandError,
)
from py_sdd_toolkit.application.context import AppConfig, SharedContext
from py_sdd_toolkit.application.registry.actions import (
    ActionDescriptor,
    ActionInputValidator,
    ActionNotFoundError,
    ActionRegistry,
    DuplicateActionError,
)
from py_sdd_toolkit.application.registry.skills import (
    DuplicateSkillError,
    SkillDescriptor,
    SkillNotFoundError,
    SkillRegistry,
)
from py_sdd_toolkit.application.results import (
    ActionActor,
    ExecutionResult,
    ExecutionResultFactory,
    NextAction,
    ResultProtocol,
    WarningItem,
)
from py_sdd_toolkit.application.state import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
    StateSnapshot,
    StateValidatorPort,
    WorkflowContext,
)

__all__ = [
    "AbstractSpecState",
    "AbstractState",
    "AbstractTaskState",
    "ActionActor",
    "ActionDescriptor",
    "ActionInputValidator",
    "ActionNotFoundError",
    "ActionRegistry",
    "AppConfig",
    "BaseCommand",
    "BaseContainer",
    "BaseOrchestrator",
    "BaseUseCase",
    "DuplicateActionError",
    "DuplicateSkillError",
    "ExecutionResult",
    "ExecutionResultFactory",
    "IrreversibleCommand",
    "IrreversibleCommandError",
    "LoggerPort",
    "NeutralState",
    "NextAction",
    "ResultProtocol",
    "SharedContext",
    "SharedContextFactory",
    "SkillDescriptor",
    "SkillNotFoundError",
    "SkillRegistry",
    "StateSnapshot",
    "StateValidatorPort",
    "WarningItem",
    "WorkflowContext",
]
