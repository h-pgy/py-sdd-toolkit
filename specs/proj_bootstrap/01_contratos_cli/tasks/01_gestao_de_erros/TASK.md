---
approved: true
implemented: false
task_type: task
spec_version: 1
depends_on: []
allowed_wiring_files:
  - pyproject.toml
fast_track: false
---

# Task 01: Gestão Central de Erros (`app/error_handling/`) e `ResultStatus`

## 1. Objetivo
Adicionar `pydantic>=2.0` às dependências de runtime e estabelecer o gestor central de erros da camada `app/` (`app/error_handling/` com catálogo de códigos `ErrorCode`, DTOs imutáveis `ErrorViolation` e `ExecutionError`, e hierarquia base `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`), além do enum semântico `ResultStatus` em `app/results/status.py`. Exceções específicas de domínio ficam fora desta task e serão definidas em seus respectivos submódulos herdando destas bases.

## 2. Dependências Prévias
Nenhuma (`depends_on: []`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:15-17` — `[project.dependencies]` (adicionar `"pydantic>=2.0"` preservando `"pyyaml>=6.0"`).
- `pyproject.toml:38-50` — regras `ruff` (`py311`, `E/F/I/N/UP/B/SIM/RUF`) e `mypy` (`strict = true`).
- `src/py_sdd_toolkit/__init__.py:1-5` — raiz do pacote Python.
- `docs/references/code_conventions/dtos_and_models.md:1-8` — convenção de `pydantic.BaseModel` com `ConfigDict(frozen=True)` e coleções imutáveis.
- `docs/references/code_conventions/exceptions.md:1-7` — convenção de exceções explícitas.
- `docs/references/code_conventions/granularity.md:1-7` — limite prático de 4 a 5 definições por arquivo e promoção a subpacote.

## 4. Escopo de Criação/Alteração da Task
- **Alteração (`allowed_wiring_files`):**
  - `pyproject.toml`: incluir `"pydantic>=2.0"` em `[project.dependencies]`.
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/__init__.py` — fachada inicial do pacote `app`.
  - `src/py_sdd_toolkit/app/results/__init__.py` — fachada inicial de `app.results` (`__all__`).
  - `src/py_sdd_toolkit/app/results/status.py` — `ResultStatus(StrEnum)` (`OK`, `BLOCKED`, `CORRUPTED`, `ERROR`).
  - `src/py_sdd_toolkit/app/error_handling/__init__.py` — fachada pública do subpacote `app.error_handling` (`__all__`).
  - `src/py_sdd_toolkit/app/error_handling/codes.py` — `ErrorCode(StrEnum)` (catálogo canônico de 16 códigos).
  - `src/py_sdd_toolkit/app/error_handling/models.py` — `ErrorViolation` e `ExecutionError` (`BaseModel`, `ConfigDict(frozen=True)`).
  - `src/py_sdd_toolkit/app/error_handling/exceptions.py` — `ApplicationError`, `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` (usando `TYPE_CHECKING` para referência opcional a `NextAction`, evitando ciclo em runtime).

## 5. Contratos e Snippets de Referência

### `app/results/status.py`
```python
from enum import StrEnum


class ResultStatus(StrEnum):
    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"
```

### `app/error_handling/codes.py`
```python
from enum import StrEnum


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

### `app/error_handling/models.py`
```python
from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.error_handling.codes import ErrorCode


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
```

### `app/error_handling/exceptions.py`
```python
from __future__ import annotations

from typing import TYPE_CHECKING

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ErrorViolation
from py_sdd_toolkit.app.results.status import ResultStatus

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.models.next_action import NextAction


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
```

## 6. Critérios Objetivos de Conclusão
1. `pyproject.toml` declara `pydantic>=2.0` e `uv run pytest`, `uv run ruff check .` e `uv run mypy .` executam limpos.
2. `ResultStatus` expõe exatamente `ok`, `blocked`, `corrupted`, `error`, e `ErrorCode` expõe exatamente os 16 códigos canônicos da `SPEC.md`.
3. `ErrorViolation` e `ExecutionError` são modelos Pydantic imutáveis (`frozen=True`) com `violations` como `tuple`.
4. `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` fixam deterministicamente `status` (`BLOCKED`, `CORRUPTED`, `ERROR`) e códigos padrão (`INVARIANT_VIOLATION`, `INTERNAL_ERROR`).
5. `app/error_handling/` não contém nenhuma exceção específica de domínio (skills, ações ou comandos) e não possui imports circulares em runtime.
6. Cobertura de 5 a 8 testes unitários em `tests/app/error_handling/`.
