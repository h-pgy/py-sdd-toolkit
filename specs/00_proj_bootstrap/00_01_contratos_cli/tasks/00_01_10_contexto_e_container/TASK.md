---
approved: true
implemented: true
task_type: task
spec_version: 1
depends_on:
  - 00_01_02_skill_registry
  - 00_01_04_estados_abstratos_e_validador
  - 00_01_08_ciclo_de_vida_app
  - 00_01_09_action_registry
allowed_wiring_files:
  - src/py_sdd_toolkit/app/base/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 10: Contexto Compartilhado (`SharedContext`) e Container Base (`BaseContainer`)

## 1. Objetivo
Implementar `AppConfig` e `SharedContext` (já nascendo completo com `config`, `state_validator`, `action_registry` e `skill_registry`, sem necessidade de wiring posterior) em `app/context.py`, além do contrato abstrato de injeção de dependências `BaseContainer[TOrchestrator]` em `app/base/container.py`.

## 2. Dependências Prévias
- `00_01_02_skill_registry` (fornece `SkillRegistry`).
- `00_01_04_estados_abstratos_e_validador` (fornece `StateValidatorPort`).
- `00_01_08_ciclo_de_vida_app` (fornece `BaseOrchestrator`).
- `00_01_09_action_registry` (fornece `ActionRegistry`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/state/ports.py` — `StateValidatorPort` (Task 04).
- `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator` (Task 08).
- `src/py_sdd_toolkit/app/registry/actions/registry.py` — `ActionRegistry` (Task 09).
- `docs/references/code_conventions/config_and_globals.md:1-8` — configuração tipada via `SharedContext`, sem estado global mutável.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/context.py` — `AppConfig(BaseModel)` (`frozen=True`, `project_root: Path`, `debug: bool = False`) e `SharedContext` (`@dataclass(frozen=True)`, contendo `config`, `state_validator`, `action_registry` e `skill_registry`).
  - `src/py_sdd_toolkit/app/base/container.py` — `BaseContainer(ABC, Generic[TOrchestrator])` recebendo `SharedContext` no `__init__` e definindo `build(self) -> TOrchestrator`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/base/__init__.py` — reexportar `BaseContainer`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `AppConfig`, `SharedContext` e `BaseContainer`.

## 5. Contratos e Snippets de Referência

### `app/context.py`
```python
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.state.ports import StateValidatorPort


class AppConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    project_root: Path
    debug: bool = False


@dataclass(frozen=True)
class SharedContext:
    config: AppConfig
    state_validator: StateValidatorPort | None = None
    action_registry: ActionRegistry | None = None
    skill_registry: SkillRegistry | None = None
```

### `app/base/container.py`
```python
from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
from py_sdd_toolkit.app.context import SharedContext

TOrchestrator = TypeVar("TOrchestrator", bound=BaseOrchestrator[Any, Any])


class BaseContainer(ABC, Generic[TOrchestrator]):
    def __init__(self, context: SharedContext) -> None:
        self._context = context

    @abstractmethod
    def build(self) -> TOrchestrator: ...
```

## 6. Critérios Objetivos de Conclusão
1. `AppConfig` é imutável (`frozen=True`), aceita `project_root: Path` (incluindo coerção de `str` para `Path` via Pydantic) e assume `debug=False` por padrão.
2. `SharedContext` é imutável (`frozen=True`) e agrega `config`, `state_validator`, `action_registry` e `skill_registry` sem estado global mutável.
3. `BaseContainer` é abstrato (exige implementação de `build()`), recebe `SharedContext` e constrói instâncias tipadas de `BaseOrchestrator`.
4. `ActionDescriptor.orchestrator_factory` integra-se diretamente com `SharedContext` e `BaseContainer.build()` sob `mypy --strict`.
5. Cobertura de 5 a 7 testes unitários em `tests/app/` com `ruff` e `mypy --strict` limpos.
