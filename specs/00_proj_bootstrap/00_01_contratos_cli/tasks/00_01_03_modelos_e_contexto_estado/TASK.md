---
approved: true
implemented: true
task_type: task
spec_version: 2
depends_on:
  - 00_01_01_gestao_de_erros
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 03: Hierarquia Abstrata de Estados, Contexto e `StateSnapshot` (`app/state/`)

## 1. Objetivo
Implementar a hierarquia abstrata tipada de estados (`AbstractState`, `AbstractSpecState`, `AbstractTaskState` e `NeutralState`) e o subpacote de modelos `app/state/models/` (`WorkflowContext` e `StateSnapshot`), garantindo que `StateSnapshot` componha exclusivamente instâncias tipadas de estado (rejeitando `str` soltas), valide invariantes de estado neutro e serialize deterministicamente para o formato JSON canônico (`name`, `is_neutral`, `spec_state`, `task_state`) sem acoplar nenhum estado concreto de `services/domain/state_machine/`.

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (garante `pydantic>=2.0` instalado e pacote `app/` inicializado).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/code_conventions/dtos_and_models.md:1-8` — convenção de `pydantic.BaseModel` com `ConfigDict(frozen=True)`.
- `docs/references/code_conventions/granularity.md:1-7` — organização de modelos em subpacote com `__init__.py` e `__all__`.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/state/__init__.py` — fachada inicial do subpacote `app.state` (`__all__`).
  - `src/py_sdd_toolkit/app/state/base.py` — `AbstractState(ABC)`, `AbstractSpecState(AbstractState, ABC)`, `AbstractTaskState(AbstractState, ABC)` e `NeutralState(AbstractState)`.
  - `src/py_sdd_toolkit/app/state/models/__init__.py` — fachada pública de `app.state.models` (`__all__`).
  - `src/py_sdd_toolkit/app/state/models/context.py` — `WorkflowContext(BaseModel)` (`frozen=True`, campos opcionais `branch`, `epic`, `spec_dir`, `task_dir`).
  - `src/py_sdd_toolkit/app/state/models/snapshot.py` — `StateSnapshot(BaseModel)` (`frozen=True`, `arbitrary_types_allowed=True`) compondo `state: AbstractState`, `spec_state: AbstractSpecState | None = None`, `task_state: AbstractTaskState | None = None`, com `@model_validator` de invariante neutro e `@model_serializer` serializando para `str | bool | None`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext` e `StateSnapshot`.

## 5. Contratos e Snippets de Referência

### `app/state/base.py`
```python
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class AbstractState(ABC):
    name: ClassVar[str]
    is_neutral: ClassVar[bool] = False

    @abstractmethod
    def to_snapshot(self) -> StateSnapshot: ...


class AbstractSpecState(AbstractState, ABC):
    pass


class AbstractTaskState(AbstractState, ABC):
    pass


class NeutralState(AbstractState):
    name: ClassVar[str] = "NEUTRAL"
    is_neutral: ClassVar[bool] = True

    def to_snapshot(self) -> StateSnapshot:
        from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

        return StateSnapshot(state=self)
```

### `app/state/models/context.py`
```python
from pydantic import BaseModel, ConfigDict


class WorkflowContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    branch: str | None = None
    epic: str | None = None
    spec_dir: str | None = None
    task_dir: str | None = None
```

### `app/state/models/snapshot.py`
```python
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, model_serializer, model_validator

from py_sdd_toolkit.app.state.base import (
    AbstractSpecState,
    AbstractState,
    AbstractTaskState,
)


class StateSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    state: AbstractState
    spec_state: AbstractSpecState | None = None
    task_state: AbstractTaskState | None = None

    @model_validator(mode="after")
    def _validate_neutral_invariant(self) -> StateSnapshot:
        if self.state.is_neutral and (
            self.spec_state is not None or self.task_state is not None
        ):
            raise ValueError(
                "Estado neutro não pode conter spec_state ou task_state."
            )
        return self

    @property
    def name(self) -> str:
        return self.state.name

    @property
    def is_neutral(self) -> bool:
        return self.state.is_neutral

    @model_serializer(mode="plain")
    def _serialize_model(self) -> dict[str, str | bool | None]:
        return {
            "name": self.state.name,
            "is_neutral": self.state.is_neutral,
            "spec_state": self.spec_state.name if self.spec_state is not None else None,
            "task_state": self.task_state.name if self.task_state is not None else None,
        }
```

## 6. Critérios Objetivos de Conclusão
1. `AbstractState`, `AbstractSpecState` e `AbstractTaskState` não podem ser instanciadas diretamente sem implementar `to_snapshot()`.
2. `NeutralState().to_snapshot()` retorna `StateSnapshot` tipado com `name == "NEUTRAL"`, `is_neutral is True`, `spec_state is None` e `task_state is None`.
3. `StateSnapshot` aceita apenas instâncias tipadas (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`), rejeita `str` soltas e tipos trocados (ex.: `AbstractTaskState` em `spec_state`) e rejeita estado neutro combinado com `spec_state`/`task_state`.
4. `WorkflowContext` instancia com todos os campos `None` por padrão, aceita preenchimento parcial/completo e ambos os DTOs rejeitam mutação (`frozen=True`).
5. `StateSnapshot.model_dump(mode="json")` e `WorkflowContext.model_dump(mode="json")` serializam deterministicamente para o formato JSON canônico da `SPEC.md` (`{"name", "is_neutral", "spec_state", "task_state"}` com estados convertidos para `str`).
6. `app/state/` não possui dependências de `results/`, `registry/` ou `services/`.
7. Cobertura de 6 a 8 testes unitários em `tests/app/state/` com `ruff` e `mypy --strict` limpos.
