---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 01_gestao_de_erros
  - 04_estados_abstratos_e_validador
  - 05_modelos_resultado
  - 08_ciclo_de_vida_app
allowed_wiring_files:
  - src/py_sdd_toolkit/app/registry/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 09: Submódulo de Registro de Ações (`app/registry/actions/`)

## 1. Objetivo
Implementar o submódulo isolado `app/registry/actions/` contendo `ActionDescriptor`, as exceções de domínio de ações (`ActionNotFoundError`, `DuplicateActionError`) herdando das bases de `app/error_handling/` e `ActionRegistry` (cadastro/consulta de ações, geração determinística de JSON Schema de `InputDTO`, validação fail-fast de payloads JSON/`Mapping` com `ErrorViolation` por campo e validação de `NextAction`).

## 2. Dependências Prévias
- `01_gestao_de_erros` (fornece `BlockedActionError`, `InternalApplicationError`, `ErrorCode`, `ErrorViolation`).
- `04_estados_abstratos_e_validador` (fornece `AbstractState`, `NeutralState`).
- `05_modelos_resultado` (fornece `ActionActor`, `NextAction`).
- `08_ciclo_de_vida_app` (fornece `BaseOrchestrator` e `NextActionValidatorPort`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/` — `BlockedActionError`, `InternalApplicationError`, `ErrorCode`, `ErrorViolation` (Task 01).
- `src/py_sdd_toolkit/app/registry/__init__.py` — fachada existente de `app.registry` (Task 02).
- `src/py_sdd_toolkit/app/state/base.py` — `AbstractState`, `NeutralState` (Task 04).
- `src/py_sdd_toolkit/app/results/models/next_action.py` — `ActionActor`, `NextAction` (Task 05).
- `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator` (Task 08).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/registry/actions/__init__.py` — fachada pública de `app.registry.actions` (`__all__`).
  - `src/py_sdd_toolkit/app/registry/actions/exceptions.py` — `ActionNotFoundError(BlockedActionError)` (`code = ErrorCode.INVALID_ARGUMENT`) e `DuplicateActionError(InternalApplicationError)`.
  - `src/py_sdd_toolkit/app/registry/actions/models.py` — `ActionDescriptor` (`@dataclass(frozen=True)`, campos `action`, `description`, `input_model`, `orchestrator_factory`, `required_states`).
  - `src/py_sdd_toolkit/app/registry/actions/registry.py` — `ActionRegistry` (`register`, `get`, `has`, `list_actions`, `input_schema`, `validate_input`, `validate_next_action`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/registry/__init__.py` — reexportar `ActionDescriptor`, `ActionRegistry`, `ActionNotFoundError` e `DuplicateActionError`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `ActionDescriptor`, `ActionRegistry`, `ActionNotFoundError` e `DuplicateActionError`.

## 5. Contratos e Snippets de Referência

### `app/registry/actions/exceptions.py`
```python
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError, InternalApplicationError


class ActionNotFoundError(BlockedActionError):
    def __init__(self, action: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Ação não registrada: '{action}'.",
        )


class DuplicateActionError(InternalApplicationError):
    def __init__(self, action: str) -> None:
        super().__init__(f"Ação já registrada: '{action}'.")
```

### `app/registry/actions/models.py`
```python
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState

if TYPE_CHECKING:
    from py_sdd_toolkit.app.context import SharedContext


@dataclass(frozen=True)
class ActionDescriptor:
    action: str
    description: str
    input_model: type[BaseModel]
    orchestrator_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]]
    required_states: tuple[type[AbstractState], ...] = (NeutralState,)
```

### `app/registry/actions/registry.py`
```python
from collections.abc import Mapping
import json
from typing import Any

from pydantic import BaseModel, ValidationError

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
from py_sdd_toolkit.app.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor
from py_sdd_toolkit.app.results.models.next_action import ActionActor, NextAction


class ActionRegistry:
    def __init__(self) -> None:
        self._actions: dict[str, ActionDescriptor] = {}

    def register(self, descriptor: ActionDescriptor) -> None:
        if descriptor.action in self._actions:
            raise DuplicateActionError(descriptor.action)
        self._actions[descriptor.action] = descriptor

    def get(self, action: str) -> ActionDescriptor:
        try:
            return self._actions[action]
        except KeyError as exc:
            raise ActionNotFoundError(action) from exc

    def has(self, action: str) -> bool:
        return action in self._actions

    def list_actions(self) -> tuple[ActionDescriptor, ...]:
        return tuple(self._actions.values())

    def input_schema(self, action: str) -> dict[str, Any]:
        return self.get(action).input_model.model_json_schema()

    def validate_input(
        self,
        action: str,
        raw_payload: str | Mapping[str, Any],
    ) -> BaseModel:
        descriptor = self.get(action)
        data: Any
        if isinstance(raw_payload, str):
            try:
                data = json.loads(raw_payload)
            except json.JSONDecodeError as exc:
                raise BlockedActionError(
                    code=ErrorCode.INVALID_ARGUMENT,
                    message="Payload JSON inválido.",
                    violations=(
                        ErrorViolation(
                            rule="invalid_json",
                            target="input",
                            detail=exc.msg,
                        ),
                    ),
                ) from exc
        else:
            data = dict(raw_payload)

        try:
            return descriptor.input_model.model_validate(data)
        except ValidationError as exc:
            violations = tuple(
                ErrorViolation(
                    rule=err["type"],
                    target=".".join(str(part) for part in err["loc"]) or "input",
                    detail=err["msg"],
                )
                for err in exc.errors()
            )
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Argumentos inválidos para ação '{action}'.",
                violations=violations,
            ) from exc

    def validate_next_action(self, next_action: NextAction) -> None:
        if next_action.is_external:
            if next_action.actor != ActionActor.HUMAN:
                raise BlockedActionError(
                    code=ErrorCode.INVALID_ARGUMENT,
                    message="Ação externa exige actor=human.",
                )
            return
        if not self.has(next_action.action):
            raise ActionNotFoundError(next_action.action)
```

## 6. Critérios Objetivos de Conclusão
1. `ActionRegistry` registra, consulta e lista `ActionDescriptor` sem estado global mutável, lançando `DuplicateActionError` (`ERROR`) em duplicidade e `ActionNotFoundError` (`BLOCKED`, `INVALID_ARGUMENT`) em ação inexistente.
2. `input_schema(action)` retorna o JSON Schema determinístico gerado por `descriptor.input_model.model_json_schema()`.
3. `validate_input(action, raw_payload)` aceita `str` JSON ou `Mapping` válidos retornando a instância tipada de `input_model`, e converte JSON malformado ou `ValidationError` em `BlockedActionError(ErrorCode.INVALID_ARGUMENT)` populando `ErrorViolation` por campo inválido.
4. `validate_next_action(next_action)` rejeita com `ActionNotFoundError` ações internas não registradas e aceita ações externas (`is_external=True`) atribuídas a `ActionActor.HUMAN`.
5. `ActionRegistry` satisfaz `NextActionValidatorPort` sob `mypy --strict`.
6. Cobertura de 6 a 9 testes unitários em `tests/app/registry/actions/` com `ruff` e `mypy --strict` limpos.
