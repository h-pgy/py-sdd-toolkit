---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on: []
allowed_wiring_files:
  - pyproject.toml
fast_track: false
---

# Task 01: Exceções Semânticas, SkillRegistry e Modelos Base de Resultado

## 1. Objetivo
Adicionar `pydantic>=2.0` às dependências de runtime e estabelecer a fundação tipada sem dependências externas internas da camada `app/`: enums canônicos (`ResultStatus`, `ActionActor`, `ErrorCode`), hierarquia de exceções semânticas (`app/exceptions.py`), registro tipado de skills (`SkillDescriptor`, `SkillRegistry`) e modelos imutáveis de resultado (`ErrorViolation`, `ExecutionError`, `WarningItem`, `NextAction`, `WorkflowContext`).

## 2. Dependências Prévias
Nenhuma (`depends_on: []`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:15-17` — `[project.dependencies]` (adicionar `"pydantic>=2.0"` preservando `"pyyaml>=6.0"`).
- `pyproject.toml:38-50` — regras `ruff` (`py311`, `E/F/I/N/UP/B/SIM/RUF`) e `mypy` (`strict = true`).
- `src/py_sdd_toolkit/__init__.py:1-5` — raiz do pacote Python.
- `docs/references/code_conventions/dtos_and_models.md:1-8` — convenção de `pydantic.BaseModel` com `ConfigDict(frozen=True)` e coleções imutáveis.
- `docs/references/code_conventions/exceptions.md:1-7` — convenção de exceções explícitas.

## 4. Escopo de Criação/Alteração da Task
- **Alteração (`allowed_wiring_files`):**
  - `pyproject.toml`: incluir `"pydantic>=2.0"` em `[project.dependencies]`.
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/__init__.py` — fachada inicial do pacote `app`.
  - `src/py_sdd_toolkit/app/results/__init__.py` — fachada do subpacote `app.results` (`__all__`).
  - `src/py_sdd_toolkit/app/results/enums.py` — `ResultStatus`, `ActionActor` e `ErrorCode` (catálogo canônico de 16 códigos).
  - `src/py_sdd_toolkit/app/exceptions.py` — `ApplicationError`, `BlockedActionError`, `ActionNotFoundError`, `SkillNotFoundError`, `CorruptedStateError`, `InternalApplicationError`, `DuplicateActionError`, `DuplicateSkillError`, `IrreversibleCommandError` (usando `TYPE_CHECKING` para referências a modelos de `app/results/models.py`, evitando ciclo em runtime).
  - `src/py_sdd_toolkit/app/registry/__init__.py` — fachada do subpacote `app.registry` (`__all__`).
  - `src/py_sdd_toolkit/app/registry/skills.py` — `SkillDescriptor` (`BaseModel`, `frozen=True`) e `SkillRegistry` (`register`, `get`, `has`, `list_skills`, `validate_skill`).
  - `src/py_sdd_toolkit/app/results/models.py` — `ErrorViolation`, `ExecutionError`, `WarningItem`, `NextAction` (com validador de invariante `is_external=True -> actor == ActionActor.HUMAN` e `params` imutável) e `WorkflowContext`.

## 5. Contratos e Snippets de Referência

### `app/results/enums.py`
```python
from enum import StrEnum


class ResultStatus(StrEnum):
    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"


class ActionActor(StrEnum):
    AGENT = "agent"
    HUMAN = "human"


class ErrorCode(StrEnum):
    PROTECTED_BRANCH = "PROTECTED_BRANCH"
    BRANCH_MISMATCH = "BRANCH_MISMATCH"
    AMBIGUOUS_ACTIVE_SPEC = "AMBIGUOUS_ACTIVE_SPEC"
    GATE_PRECONDITION_FAILED = "GATE_PRECONDITION_FAILED"
    SPEC_VERSION_OUTDATED = "SPEC_VERSION_OUTDATED"
    TEST_COUNT_OUT_OF_BOUNDS = "TEST_COUNT_OUT_OF_BOUNDS"
    TEST_HASH_MISMATCH = "TEST_HASH_MISMATCH"
    TESTS_FAILED = "TESTS_FAILED"
    CHECK_FAILED = "CHECK_FAILED"
    ARCH_VIOLATION = "ARCH_VIOLATION"
    REFS_BROKEN = "REFS_BROKEN"
    CONFIG_MISSING = "CONFIG_MISSING"
    INVALID_ARGUMENT = "INVALID_ARGUMENT"
    INVARIANT_VIOLATION = "INVARIANT_VIOLATION"
    CYCLIC_TASK_DEPENDENCY = "CYCLIC_TASK_DEPENDENCY"
    INTERNAL_ERROR = "INTERNAL_ERROR"
```

### `app/exceptions.py`
```python
from __future__ import annotations

from typing import TYPE_CHECKING

from py_sdd_toolkit.app.results.enums import ErrorCode, ResultStatus

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.models import ErrorViolation, NextAction


class ApplicationError(Exception):
    def __init__(
        self,
        *,
        code: ErrorCode,
        message: str,
        status: ResultStatus,
        violations: tuple[ErrorViolation, ...] = (),
        log_path: str | None = None,
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.violations = violations
        self.log_path = log_path
        self.next_action = next_action


class BlockedActionError(ApplicationError):
    def __init__(
        self,
        *,
        code: ErrorCode,
        message: str,
        violations: tuple[ErrorViolation, ...] = (),
        log_path: str | None = None,
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            status=ResultStatus.BLOCKED,
            violations=violations,
            log_path=log_path,
            next_action=next_action,
        )


class ActionNotFoundError(BlockedActionError):
    def __init__(self, action: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Ação não registrada: '{action}'.",
        )


class SkillNotFoundError(BlockedActionError):
    def __init__(self, skill_name: str) -> None:
        super().__init__(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Skill não registrada: '{skill_name}'.",
        )


class CorruptedStateError(ApplicationError):
    def __init__(
        self,
        *,
        code: ErrorCode = ErrorCode.INVARIANT_VIOLATION,
        message: str,
        violations: tuple[ErrorViolation, ...] = (),
        next_action: NextAction | None = None,
    ) -> None:
        super().__init__(
            code=code,
            message=message,
            status=ResultStatus.CORRUPTED,
            violations=violations,
            next_action=next_action,
        )


class InternalApplicationError(ApplicationError):
    def __init__(self, message: str, *, log_path: str | None = None) -> None:
        super().__init__(
            code=ErrorCode.INTERNAL_ERROR,
            message=message,
            status=ResultStatus.ERROR,
            log_path=log_path,
        )


class DuplicateActionError(InternalApplicationError): ...
class DuplicateSkillError(InternalApplicationError): ...
class IrreversibleCommandError(InternalApplicationError): ...
```

### `app/registry/skills.py`
```python
from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.exceptions import DuplicateSkillError, SkillNotFoundError


class SkillDescriptor(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    description: str


class SkillRegistry:
    def __init__(self) -> None:
        self._skills: dict[str, SkillDescriptor] = {}

    def register(self, descriptor: SkillDescriptor) -> None:
        if descriptor.name in self._skills:
            raise DuplicateSkillError(f"Skill já registrada: '{descriptor.name}'.")
        self._skills[descriptor.name] = descriptor

    def get(self, name: str) -> SkillDescriptor:
        try:
            return self._skills[name]
        except KeyError as exc:
            raise SkillNotFoundError(name) from exc

    def has(self, name: str) -> bool: ...
    def list_skills(self) -> tuple[SkillDescriptor, ...]: ...

    def validate_skill(self, skill: SkillDescriptor) -> None:
        if not self.has(skill.name):
            raise SkillNotFoundError(skill.name)
```

### `app/results/models.py`
```python
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from py_sdd_toolkit.app.registry.skills import SkillDescriptor
from py_sdd_toolkit.app.results.enums import ActionActor, ErrorCode


class ErrorViolation(BaseModel):
    model_config = ConfigDict(frozen=True)

    rule: str
    target: str
    detail: str


class ExecutionError(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: ErrorCode
    message: str
    violations: tuple[ErrorViolation, ...] = ()
    log_path: str | None = None


class WarningItem(BaseModel):
    model_config = ConfigDict(frozen=True)

    code: str
    message: str
    target: str | None = None


class WorkflowContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    branch: str | None = None
    epic: str | None = None
    spec_dir: str | None = None
    task_dir: str | None = None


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
1. `pyproject.toml` declara `pydantic>=2.0` e `uv run pytest`, `uv run ruff check .` e `uv run mypy .` executam limpos.
2. `ResultStatus`, `ActionActor` e `ErrorCode` expõem exatamente os valores canônicos da `SPEC.md` (incluindo os 16 códigos de `ErrorCode`).
3. Toda a hierarquia de `ApplicationError` fixa deterministicamente `status` (`BLOCKED`, `CORRUPTED`, `ERROR`) e códigos padrão nas subclasses folha (`ActionNotFoundError`, `SkillNotFoundError`, `DuplicateActionError`, `DuplicateSkillError`, `IrreversibleCommandError`).
4. `SkillRegistry` registra, consulta, lista e valida `SkillDescriptor` sem estado global mutável, lançando `DuplicateSkillError` em duplicidade e `SkillNotFoundError` em ausência.
5. `ErrorViolation`, `ExecutionError`, `WarningItem`, `WorkflowContext` e `NextAction` são imutáveis (`ConfigDict(frozen=True)`), rejeitam mutação e `NextAction` rejeita `is_external=True` quando `actor != ActionActor.HUMAN`.
6. Cobertura de 5 a 10 testes unitários em `tests/app/` espelhando os módulos criados.
