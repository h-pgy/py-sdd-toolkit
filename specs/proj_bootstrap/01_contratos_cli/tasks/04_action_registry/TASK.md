---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 03_comandos_e_ciclo_base_app
allowed_wiring_files:
  - src/py_sdd_toolkit/app/registry/__init__.py
  - src/py_sdd_toolkit/app/context.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 04: Registro Central de Ações (`ActionRegistry`) e Integração no `SharedContext`

## 1. Objetivo
Implementar `ActionDescriptor` e `ActionRegistry` em `app/registry/actions.py` para cadastro/consulta de ações, geração determinística de JSON Schema de `InputDTO`, validação fail-fast de payloads JSON/`Mapping` (convertendo falhas em `BlockedActionError(INVALID_ARGUMENT)` com `ErrorViolation` por campo) e validação de `NextAction`, além de conectar `action_registry` no `SharedContext`.

## 2. Dependências Prévias
- `03_comandos_e_ciclo_base_app` (fornece `SharedContext`, `BaseOrchestrator`, `BaseUseCase`, além de `exceptions.py`, `results/` e `state/` das Tasks 01–02).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/exceptions.py` — `DuplicateActionError`, `ActionNotFoundError`, `BlockedActionError` (Task 01).
- `src/py_sdd_toolkit/app/results/` — `ErrorCode`, `ErrorViolation`, `ActionActor`, `NextAction` (Task 01).
- `src/py_sdd_toolkit/app/state/` — `AbstractState`, `NeutralState` (Task 02).
- `src/py_sdd_toolkit/app/context.py` — `SharedContext` (Task 03).
- `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator` (Task 03).
- `src/py_sdd_toolkit/app/registry/__init__.py` — fachada existente de `app.registry` (Task 01).

## 4. Escopo de Criação/Alteração da Task
- **Novo arquivo:**
  - `src/py_sdd_toolkit/app/registry/actions.py` — `ActionDescriptor(BaseModel)` (`frozen=True`, `action`, `description`, `input_model`, `orchestrator_factory`, `required_states`) e `ActionRegistry` (`register`, `get`, `has`, `list_actions`, `input_schema`, `validate_input`, `validate_next_action`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/registry/__init__.py` — reexportar `ActionDescriptor` e `ActionRegistry`.
  - `src/py_sdd_toolkit/app/context.py` — adicionar o campo opcional `action_registry: ActionRegistry | None = None` em `SharedContext`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `ActionDescriptor` e `ActionRegistry`.

## 5. Contratos e Snippets de Referência

### `app/registry/actions.py`
```python
from collections.abc import Callable, Mapping
import json
from typing import Any

from pydantic import BaseModel, ConfigDict, ValidationError

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.exceptions import (
    ActionNotFoundError,
    BlockedActionError,
    DuplicateActionError,
)
from py_sdd_toolkit.app.results.enums import ActionActor, ErrorCode
from py_sdd_toolkit.app.results.models import ErrorViolation, NextAction
from py_sdd_toolkit.app.state.base import AbstractState, NeutralState


class ActionDescriptor(BaseModel):
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    action: str
    description: str
    input_model: type[BaseModel]
    orchestrator_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]]
    required_states: tuple[type[AbstractState], ...] = (NeutralState,)


class ActionRegistry:
    def __init__(self) -> None:
        self._actions: dict[str, ActionDescriptor] = {}

    def register(self, descriptor: ActionDescriptor) -> None:
        if descriptor.action in self._actions:
            raise DuplicateActionError(f"Ação já registrada: '{descriptor.action}'.")
        self._actions[descriptor.action] = descriptor

    def get(self, action: str) -> ActionDescriptor:
        try:
            return self._actions[action]
        except KeyError as exc:
            raise ActionNotFoundError(action) from exc

    def has(self, action: str) -> bool: ...
    def list_actions(self) -> tuple[ActionDescriptor, ...]: ...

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

### Wiring em `app/context.py`
```python
@dataclass(frozen=True)
class SharedContext:
    config: AppConfig
    state_validator: StateValidatorPort | None = None
    action_registry: ActionRegistry | None = None
    skill_registry: SkillRegistry | None = None
```

## 6. Critérios Objetivos de Conclusão
1. `ActionRegistry` registra, consulta e lista `ActionDescriptor` sem estado global mutável, lançando `DuplicateActionError` em duplicidade e `ActionNotFoundError` em ação inexistente.
2. `input_schema(action)` retorna o JSON Schema determinístico gerado por `descriptor.input_model.model_json_schema()`.
3. `validate_input(action, raw_payload)` aceita `str` JSON ou `Mapping` válidos retornando a instância tipada de `input_model`, e converte JSON malformado ou `ValidationError` em `BlockedActionError(ErrorCode.INVALID_ARGUMENT)` populando `ErrorViolation` por campo inválido.
4. `validate_next_action(next_action)` rejeita com `ActionNotFoundError` ações internas (`is_external=False`) não registradas e aceita ações externas (`is_external=True`) atribuídas a `ActionActor.HUMAN` sem exigir registro.
5. `SharedContext` aceita `action_registry` e `ActionRegistry` integra-se diretamente ao `BaseUseCase` sob `mypy --strict`.
6. Cobertura de 5 a 10 testes unitários em `tests/app/registry/` com `ruff` e `mypy --strict` limpos.
