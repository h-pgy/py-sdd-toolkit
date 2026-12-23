"""Fachada pública de emissores do roteador CLI."""

from py_sdd_toolkit.cli.router.emitters.emitter import CliResultEmitter
from py_sdd_toolkit.cli.router.emitters.error_mapper import map_application_error

__all__ = [
    "CliResultEmitter",
    "map_application_error",
]
