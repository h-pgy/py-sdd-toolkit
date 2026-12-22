"""Hierarquia abstrata de estados da maquina de estados (stub TDD)."""

# sdd-task: 03_modelos_e_contexto_estado

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

if TYPE_CHECKING:
    from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class AbstractState:
    name: ClassVar[str]
    is_neutral: ClassVar[bool] = False

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        raise NotImplementedError("Stub pendente da task 03_modelos_e_contexto_estado.")

    def to_snapshot(self) -> StateSnapshot:
        raise NotImplementedError("Stub pendente da task 03_modelos_e_contexto_estado.")


class AbstractSpecState(AbstractState):
    pass


class AbstractTaskState(AbstractState):
    pass


class NeutralState(AbstractState):
    name: ClassVar[str] = ""
    is_neutral: ClassVar[bool] = False
