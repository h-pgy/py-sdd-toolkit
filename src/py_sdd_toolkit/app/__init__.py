"""Camada de aplicacao do py-sdd-toolkit."""

from py_sdd_toolkit.app.registry.skills import (
    DuplicateSkillError,
    SkillDescriptor,
    SkillNotFoundError,
    SkillRegistry,
)
from py_sdd_toolkit.app.results import (
    ActionActor,
    ExecutionResult,
    ExecutionResultFactory,
    NextAction,
    ResultProtocol,
    WarningItem,
)
from py_sdd_toolkit.app.state import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
    NeutralState,
    StateSnapshot,
    StateValidatorPort,
    WorkflowContext,
)

# isort: split
# Importa app.base e app.commands após app.registry.skills para evitar ciclo de importação
# preexistente entre error_handling -> results -> registry.skills.
from py_sdd_toolkit.app.base import (
    BaseContainer,
    BaseOrchestrator,
    BaseUseCase,
    LoggerPort,
    NextActionValidatorPort,
    SkillValidatorPort,
)
from py_sdd_toolkit.app.bootstrap import SharedContextFactory
from py_sdd_toolkit.app.commands import (
    BaseCommand,
    IrreversibleCommand,
    IrreversibleCommandError,
    ReversibleCommand,
)
from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.registry.actions import (
    ActionDescriptor,
    ActionInputValidator,
    ActionNotFoundError,
    ActionRegistry,
    DuplicateActionError,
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
    "NextActionValidatorPort",
    "ResultProtocol",
    "ReversibleCommand",
    "SharedContext",
    "SharedContextFactory",
    "SkillDescriptor",
    "SkillNotFoundError",
    "SkillRegistry",
    "SkillValidatorPort",
    "StateSnapshot",
    "StateValidatorPort",
    "WarningItem",
    "WorkflowContext",
]
