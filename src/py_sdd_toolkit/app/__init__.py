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

__all__ = [
    "AbstractSpecState",
    "AbstractState",
    "AbstractTaskState",
    "ActionActor",
    "DuplicateSkillError",
    "ExecutionResult",
    "ExecutionResultFactory",
    "NeutralState",
    "NextAction",
    "ResultProtocol",
    "SkillDescriptor",
    "SkillNotFoundError",
    "SkillRegistry",
    "StateSnapshot",
    "StateValidatorPort",
    "WarningItem",
    "WorkflowContext",
]
