"""Modelos de dados do submódulo de registro de ações."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
@dataclass(frozen=True)
class ActionDescriptor:
    """Descritor imutável de uma ação registrada no catálogo."""

    action: str
    description: str
    input_model: type[BaseModel]
    orchestrator_factory: Callable[[Any], BaseOrchestrator[Any, Any]]
    required_states: tuple[type[AbstractState], ...] = (NeutralState,)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
    def __post_init__(self) -> None:
        raise NotImplementedError
