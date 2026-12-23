"""Fachada pública de dispatchers por modo do roteador CLI."""

from py_sdd_toolkit.cli.router.dispatchers.agent import AgentModeDispatcher
from py_sdd_toolkit.cli.router.dispatchers.human import HumanModeDispatcher

__all__ = [
    "AgentModeDispatcher",
    "HumanModeDispatcher",
]
