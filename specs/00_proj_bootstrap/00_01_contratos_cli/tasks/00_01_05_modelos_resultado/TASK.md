---
approved: true
implemented: true
task_type: task
spec_version: 1
depends_on:
  - 00_01_01_gestao_de_erros
  - 00_01_02_skill_registry
allowed_wiring_files:
  - src/py_sdd_toolkit/app/results/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 05: Submódulo de Modelos de Resultado (`app/results/models/`)

## 1. Objetivo
Implementar o subpacote `app/results/models/` contendo os modelos auxiliares imutáveis de resultado: `WarningItem` (`warning.py`) e `ActionActor` + `NextAction` (`next_action.py`), garantindo a invariante de que ações externas (`is_external=True`) exigem `actor == ActionActor.HUMAN` e que `params` seja imutável.

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (garante `pydantic>=2.0` e pacote `app/results/` inicializado).
- `00_01_02_skill_registry` (fornece `SkillDescriptor` referenciado por `NextAction.skill`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/registry/skills/models.py` — `SkillDescriptor` (Task 02).
- `src/py_sdd_toolkit/app/results/__init__.py` — fachada existente de `app.results` (Task 01).
- `docs/references/code_conventions/dtos_and_models.md:1-8` — imutabilidade Pydantic (`frozen=True`) e validação fail-fast.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/results/models/__init__.py` — fachada pública de `app.results.models` (`__all__`).
  - `src/py_sdd_toolkit/app/results/models/warning.py` — `WarningItem(BaseModel)` (`frozen=True`, campos `code`, `message`, `target: str | None = None`).
  - `src/py_sdd_toolkit/app/results/models/next_action.py` — `ActionActor(StrEnum)` (`AGENT`, `HUMAN`) e `NextAction(BaseModel)` (`frozen=True`, `actor`, `action`, `params` congelado via `MappingProxyType`, `skill: SkillDescriptor | None = None`, `is_external: bool = False`, com `@model_validator` rejeitando `is_external=True` quando `actor != ActionActor.HUMAN`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/results/__init__.py` — reexportar `WarningItem`, `ActionActor` e `NextAction`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `WarningItem`, `ActionActor` e `NextAction`.

## 5. Contratos e Snippets de Referência

### `app/results/models/warning.py`
```python
from pydantic import BaseModel, ConfigDict


class WarningItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: str
    message: str
    target: str | None = None
```

### `app/results/models/next_action.py`
```python
from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor


class ActionActor(StrEnum):
    AGENT = "agent"
    HUMAN = "human"


class NextAction(BaseModel):
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    actor: ActionActor
    action: str
    params: Mapping[str, Any] = Field(default_factory=lambda: MappingProxyType({}))
    skill: SkillDescriptor | None = None
    is_external: bool = False

    @field_validator("params", mode="before")
    @classmethod
    def _freeze_params(cls, value: Mapping[str, Any]) -> Mapping[str, Any]:
        return MappingProxyType(dict(value))

    @model_validator(mode="after")
    def _validate_external_actor(self) -> NextAction:
        if self.is_external and self.actor != ActionActor.HUMAN:
            raise ValueError("Ações externas (is_external=True) exigem actor=ActionActor.HUMAN.")
        return self
```

## 6. Critérios Objetivos de Conclusão
1. `WarningItem` é imutável (`frozen=True`) e aceita `target` opcional.
2. `ActionActor` expõe exatamente `agent` e `human`.
3. `NextAction` congela `params` (rejeitando mutação in-place) e aceita `skill: SkillDescriptor | None`.
4. `NextAction` rejeita `is_external=True` quando `actor == ActionActor.AGENT` e aceita `is_external=True` quando `actor == ActionActor.HUMAN`.
5. Cobertura de 5 a 7 testes unitários em `tests/app/results/models/` com `ruff` e `mypy --strict` limpos.
