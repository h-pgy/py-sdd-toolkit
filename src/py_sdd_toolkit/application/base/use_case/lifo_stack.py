# sdd-task: specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_08_ciclo_de_vida_app/TASK.md
"""Pilha LIFO genérica e encapsulada para uso interno em composição."""

from typing import Generic, TypeVar

TItem = TypeVar("TItem")


class LifoStack(Generic[TItem]):
    """Pilha LIFO encapsulada, sem acesso aleatório ou mutação fora de ordem."""

    __slots__ = ("__items",)

    def __init__(self) -> None:
        self.__items: list[TItem] = []

    def push(self, item: TItem) -> None:
        self.__items.append(item)

    def pop(self) -> TItem | None:
        if not self.__items:
            return None
        return self.__items.pop()

    def is_empty(self) -> bool:
        return not self.__items
