---
approved: true
implemented: true
task_type: task
spec_version: 1
depends_on:
  - 00_01_01_gestao_de_erros
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 02: Submódulo de Registro de Skills (`app/registry/skills/`)

## 1. Objetivo
Implementar o submódulo isolado `app/registry/skills/` contendo o descritor imutável `SkillDescriptor`, as exceções de domínio de skills (`SkillNotFoundError`, `DuplicateSkillError`) herdando das bases de `app/error_handling/` e o registro `SkillRegistry` sem estado global mutável.

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (fornece `BlockedActionError`, `InternalApplicationError` e `ErrorCode` em `app/error_handling/`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/exceptions.py` — `BlockedActionError`, `InternalApplicationError` (Task 01).
- `src/py_sdd_toolkit/app/error_handling/codes.py` — `ErrorCode.INVALID_ARGUMENT` (Task 01).
- `docs/references/code_conventions/dtos_and_models.md:1-8` — `pydantic.BaseModel` com `ConfigDict(frozen=True)`.
- `docs/references/code_conventions/config_and_globals.md:1-8` — proibição de estado global mutável em nível de módulo.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/registry/__init__.py` — fachada inicial do pacote `app.registry` (`__all__`).
  - `src/py_sdd_toolkit/app/registry/skills/__init__.py` — fachada pública de `app.registry.skills` (`__all__`).
  - `src/py_sdd_toolkit/app/registry/skills/models.py` — `SkillDescriptor(BaseModel)` (`frozen=True`, campos `name: str`, `description: str`).
  - `src/py_sdd_toolkit/app/registry/skills/exceptions.py` — `SkillNotFoundError(BlockedActionError)` (`code = ErrorCode.INVALID_ARGUMENT`) e `DuplicateSkillError(InternalApplicationError)`.
  - `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (`skills` via `@property`/`@skills.setter`, `register`, `get`, `has`, `validate_skill`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `SkillDescriptor`, `SkillRegistry`, `SkillNotFoundError` e `DuplicateSkillError`.

## 5. Contratos e Snippets de Referência

### `app/registry/skills/models.py`
```python
from pydantic import BaseModel, ConfigDict


class SkillDescriptor(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    description: str
```

### `app/registry/skills/exceptions.py`
```python
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError, InternalApplicationError


class SkillNotFoundError(BlockedActionError):
    def __init__(self, skill_name: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Skill não registrada: '{skill_name}'.",
        )


class DuplicateSkillError(InternalApplicationError):
    def __init__(self, skill_name: str) -> None:
        super().__init__(f"Skill já registrada: '{skill_name}'.")
```

### `app/registry/skills/registry.py`
```python
from collections.abc import Iterable

from py_sdd_toolkit.app.registry.skills.exceptions import (
    DuplicateSkillError,
    SkillNotFoundError,
)
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor


class SkillRegistry:
    def __init__(self) -> None:
        self._skills: dict[str, SkillDescriptor] = {}

    @property
    def skills(self) -> tuple[SkillDescriptor, ...]:
        return tuple(self._skills.values())

    @skills.setter
    def skills(self, descriptors: Iterable[SkillDescriptor]) -> None:
        new_skills: dict[str, SkillDescriptor] = {}
        for descriptor in descriptors:
            if descriptor.name in new_skills:
                raise DuplicateSkillError(descriptor.name)
            new_skills[descriptor.name] = descriptor
        self._skills = new_skills

    def register(self, descriptor: SkillDescriptor) -> None:
        if descriptor.name in self._skills:
            raise DuplicateSkillError(descriptor.name)
        self._skills[descriptor.name] = descriptor

    def get(self, name: str) -> SkillDescriptor:
        try:
            return self._skills[name]
        except KeyError as exc:
            raise SkillNotFoundError(name) from exc

    def has(self, name: str) -> bool:
        return name in self._skills

    def validate_skill(self, skill: SkillDescriptor) -> None:
        if not self.has(skill.name):
            raise SkillNotFoundError(skill.name)
```

## 6. Critérios Objetivos de Conclusão
1. `SkillDescriptor` é imutável (`frozen=True`) e valida campos `name` e `description`.
2. `SkillRegistry` registra (`register`), substitui em lote (`skills` via `@skills.setter` com atualização atômica e validação de duplicidade), consulta (`get`/`has`) e lista (`skills` via `@property`) skills de forma isolada por instância (sem estado global).
3. Registrar skill duplicada lança `DuplicateSkillError` (subclasse de `InternalApplicationError`, `status=ERROR`, `code=INTERNAL_ERROR`).
4. Consultar ou validar skill inexistente lança `SkillNotFoundError` (subclasse de `BlockedActionError`, `status=BLOCKED`, `code=INVALID_ARGUMENT`).
5. Cobertura de 5 a 8 testes unitários em `tests/app/registry/skills/` com `ruff` e `mypy --strict` limpos.
