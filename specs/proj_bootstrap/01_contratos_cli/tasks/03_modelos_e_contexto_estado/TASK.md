---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 01_gestao_de_erros
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 03: Modelos e Contexto de Estado (`app/state/models/`)

## 1. Objetivo
Implementar o subpacote de modelos de estado `app/state/models/` definindo os DTOs imutáveis que descrevem onde o fluxo SDD se encontra (`WorkflowContext`) e o retrato serializável do estado avaliado (`StateSnapshot`), sem acoplar nenhum estado concreto de `services/domain/state_machine/`.

## 2. Dependências Prévias
- `01_gestao_de_erros` (garante `pydantic>=2.0` instalado e pacote `app/` inicializado).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/code_conventions/dtos_and_models.md:1-8` — convenção de `pydantic.BaseModel` com `ConfigDict(frozen=True)`.
- `docs/references/code_conventions/granularity.md:1-7` — organização de modelos em subpacote com `__init__.py` e `__all__`.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/state/__init__.py` — fachada inicial do subpacote `app.state` (`__all__`).
  - `src/py_sdd_toolkit/app/state/models/__init__.py` — fachada pública de `app.state.models` (`__all__`).
  - `src/py_sdd_toolkit/app/state/models/context.py` — `WorkflowContext(BaseModel)` (`frozen=True`, campos opcionais `branch`, `epic`, `spec_dir`, `task_dir`).
  - `src/py_sdd_toolkit/app/state/models/snapshot.py` — `StateSnapshot(BaseModel)` (`frozen=True`, campos `name: str`, `is_neutral: bool = False`, `spec_state: str | None = None`, `task_state: str | None = None`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `WorkflowContext` e `StateSnapshot`.

## 5. Contratos e Snippets de Referência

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
from pydantic import BaseModel, ConfigDict


class StateSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    is_neutral: bool = False
    spec_state: str | None = None
    task_state: str | None = None
```

## 6. Critérios Objetivos de Conclusão
1. `WorkflowContext` instancia com todos os campos `None` por padrão, aceita preenchimento parcial/completo e rejeita mutação (`frozen=True`).
2. `StateSnapshot` exige `name`, assume `is_neutral=False` e `spec_state`/`task_state=None` por padrão e rejeita mutação.
3. Ambos serializam de forma determinística via `model_dump(mode="json")` com chaves exatas compatíveis com o contrato da `SPEC.md`.
4. `app/state/models/` não possui dependências de `results/`, `registry/` ou `services/`.
5. Cobertura de 5 a 7 testes unitários em `tests/app/state/` com `ruff` e `mypy --strict` limpos.
