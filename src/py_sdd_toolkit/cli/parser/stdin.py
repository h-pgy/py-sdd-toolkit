# sdd-task: specs/00_proj_bootstrap/00_04_refatoracao_application/tasks/00_04_09_leitura_da_entrada/TASK.md
"""Leitura do payload do `sdd_agent`."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.ports import StdinPort


class AgentPayloadReader:
    """Lê o payload do `sdd_agent`: `--input`, depois pipe, depois `{}`."""

    def __init__(self, stdin: StdinPort | None) -> None:
        self._stdin = stdin  # None: o processo começou com stdin fechado

    def read(self, raw_input: str | None) -> str:
        raise NotImplementedError
