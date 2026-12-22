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
# Importa app.commands apos app.registry.skills para evitar ciclo de importacao
# preexistente entre error_handling -> results -> registry.skills.
from py_sdd_toolkit.app.commands import (
    BaseCommand,
    IrreversibleCommand,
    IrreversibleCommandError,
    ReversibleCommand,
)

__all__ = [
    "AbstractSpecState",
    "AbstractState",
    "AbstractTaskState",
    "ActionActor",
    "BaseCommand",
    "DuplicateSkillError",
    "ExecutionResult",
    "ExecutionResultFactory",
    "IrreversibleCommand",
    "IrreversibleCommandError",
    "NeutralState",
    "NextAction",
    "ResultProtocol",
    "ReversibleCommand",
    "SkillDescriptor",
    "SkillNotFoundError",
    "SkillRegistry",
    "StateSnapshot",
    "StateValidatorPort",
    "WarningItem",
    "WorkflowContext",
]
