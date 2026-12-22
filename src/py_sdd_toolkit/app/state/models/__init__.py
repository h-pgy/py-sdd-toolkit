"""Subpacote de modelos imutaveis de estado e contexto."""

from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

__all__ = [
    "StateSnapshot",
    "WorkflowContext",
]
