"""Fachada pública do submódulo de registro de ações."""

from py_sdd_toolkit.application.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.application.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.application.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.application.registry.actions.registry import ActionRegistry

__all__ = [
    "ActionDescriptor",
    "ActionInputValidator",
    "ActionNotFoundError",
    "ActionRegistry",
    "DuplicateActionError",
]
