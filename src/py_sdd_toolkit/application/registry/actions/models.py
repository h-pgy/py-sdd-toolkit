# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_09_action_registry/TASK.md
"""Modelos de dados do submódulo de registro de ações."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from py_sdd_toolkit.application.state.base import AbstractState, NeutralState

if TYPE_CHECKING:
    from py_sdd_toolkit.application.base.orchestrator import BaseOrchestrator
    from py_sdd_toolkit.application.context import SharedContext


@dataclass(frozen=True)
class ActionDescriptor:
    """Descritor imutável de uma ação registrada no catálogo."""

    action: str
    description: str
    input_model: type[BaseModel]
    orchestrator_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]]
    required_states: tuple[type[AbstractState], ...] = (NeutralState,)
