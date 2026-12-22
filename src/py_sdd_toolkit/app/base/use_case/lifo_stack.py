"""Pilha LIFO genérica e encapsulada para uso interno em composição."""

from typing import Generic, TypeVar

TItem = TypeVar("TItem")


# sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
class LifoStack(Generic[TItem]):
    """Pilha LIFO encapsulada, sem acesso aleatório ou mutação fora de ordem."""

    __slots__ = ("__items",)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def __init__(self) -> None:
        self.__items: list[TItem] = []

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def push(self, item: TItem) -> None:
        self.__items.append(item)

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def pop(self) -> TItem | None:
        if not self.__items:
            return None
        return self.__items.pop()

    # sdd-task: specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
    def is_empty(self) -> bool:
        return not self.__items
