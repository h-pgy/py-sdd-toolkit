---
approved: true
implemented: true
task_type: task
spec_version: 3
depends_on:
  - 00_01_01_gestao_de_erros
  - 00_01_03_modelos_e_contexto_estado
  - 00_01_05_modelos_resultado
allowed_wiring_files:
  - src/py_sdd_toolkit/app/results/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 06: Protocolo de Resultado, `ExecutionResult` e `ExecutionResultFactory` (`app/results/`)

## 1. Objetivo
Completar o pacote `app/results/` separando explicitamente modelo e criação:
- o protocolo agnóstico de leitura `ResultProtocol[TOutput_co]` (sem `schema_version` nem `exit_code`);
- o modelo tipado e imutável `ExecutionResult[TOutput_co]` com validador de invariante `status`/`error` e helpers de inspeção;
- a classe fábrica dedicada `ExecutionResultFactory` (`ok`, `blocked`, `corrupted`, `failed`), respeitando SRP (1 classe de comportamento por arquivo, sem misturar métodos fábrica no modelo de dados).

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (fornece `ResultStatus`, `ErrorCode` e `ExecutionError`).
- `00_01_03_modelos_e_contexto_estado` (fornece `WorkflowContext`, `StateSnapshot` e `NeutralState` para o default de `state`).
- `00_01_05_modelos_resultado` (fornece `WarningItem` e `NextAction`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/results/status.py` — `ResultStatus` (Task 01).
- `src/py_sdd_toolkit/app/error_handling/` — `ErrorCode`, `ExecutionError` (Task 01).
- `src/py_sdd_toolkit/app/state/` — `WorkflowContext`, `StateSnapshot`, `NeutralState` (Task 03).
- `src/py_sdd_toolkit/app/results/models/` — `WarningItem`, `NextAction` (Task 05).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/results/protocol.py` — `ResultProtocol(Protocol[TOutput_co])` somente leitura, sem `schema_version` nem `exit_code`.
  - `src/py_sdd_toolkit/app/results/execution.py` — `ExecutionResult(BaseModel, Generic[TOutput_co])` imutável implementando `ResultProtocol[TOutput_co]`, contendo exclusivamente o modelo de dados, o `@model_validator` de invariante `status`/`error` e os helpers de inspeção (`is_ok`, `has_errors`, `has_warnings`, `has_error_code`, `violation_rules`).
  - `src/py_sdd_toolkit/app/results/factory.py` — `ExecutionResultFactory` (classe fábrica dedicada expondo `ok`, `blocked`, `corrupted` e `failed` para construção tipada de `ExecutionResult`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/results/__init__.py` — reexportar `ResultProtocol`, `ExecutionResult` e `ExecutionResultFactory`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `ResultProtocol`, `ExecutionResult` e `ExecutionResultFactory`.

## 5. Contratos e Snippets de Referência

### `app/results/protocol.py`
```python
from typing import Protocol, TypeVar

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

TOutput_co = TypeVar("TOutput_co", covariant=True)


class ResultProtocol(Protocol[TOutput_co]):
    @property
    def status(self) -> ResultStatus: ...
    @property
    def action(self) -> str: ...
    @property
    def data(self) -> TOutput_co | None: ...
    @property
    def error(self) -> ExecutionError | None: ...
    @property
    def warnings(self) -> tuple[WarningItem, ...]: ...
    @property
    def next_action(self) -> NextAction | None: ...
    @property
    def context(self) -> WorkflowContext: ...
    @property
    def state(self) -> StateSnapshot: ...
    @property
    def is_ok(self) -> bool: ...
    @property
    def has_errors(self) -> bool: ...
    @property
    def has_warnings(self) -> bool: ...
```

### `app/results/execution.py`
```python
from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.protocol import ResultProtocol

TOutput_co = TypeVar("TOutput_co", covariant=True)


class ExecutionResult(BaseModel, Generic[TOutput_co]):
    model_config = ConfigDict(frozen=True)

    status: ResultStatus
    action: str
    data: TOutput_co | None = None
    error: ExecutionError | None = None
    warnings: tuple[WarningItem, ...] = ()
    next_action: NextAction | None = None
    context: WorkflowContext = Field(default_factory=WorkflowContext)
    state: StateSnapshot = Field(default_factory=lambda: NeutralState().to_snapshot())

    @model_validator(mode="after")
    def _validate_status_error_invariant(self) -> ExecutionResult[TOutput_co]:
        if self.status == ResultStatus.OK and self.error is not None:
            raise ValueError("ExecutionResult com status=OK não pode conter error.")
        if self.status != ResultStatus.OK and self.error is None:
            raise ValueError("ExecutionResult com status!=OK exige error preenchido.")
        return self

    @property
    def is_ok(self) -> bool:
        return self.status == ResultStatus.OK

    @property
    def has_errors(self) -> bool:
        return self.error is not None

    @property
    def has_warnings(self) -> bool:
        return bool(self.warnings)

    def has_error_code(self, code: ErrorCode) -> bool:
        return self.error is not None and self.error.code == code

    def violation_rules(self) -> tuple[str, ...]:
        if self.error is None:
            return ()
        return tuple(v.rule for v in self.error.violations)


if TYPE_CHECKING:
    def _assert_result_protocol_conformance(
        result: ExecutionResult[TOutput_co],
    ) -> ResultProtocol[TOutput_co]:
        return result
```

### `app/results/factory.py`
```python
from __future__ import annotations

from typing import Never, TypeVar, overload

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.app.state.base import NeutralState
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

TOutput = TypeVar("TOutput")


class ExecutionResultFactory:
    @overload
    @staticmethod
    def ok(
        *,
        action: str,
        data: None = None,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[None]: ...

    @overload
    @staticmethod
    def ok(
        *,
        action: str,
        data: TOutput,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[TOutput]: ...

    @staticmethod
    def ok(
        *,
        action: str,
        data: TOutput | None = None,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[TOutput] | ExecutionResult[None]: ...

    @staticmethod
    def blocked(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]: ...

    @staticmethod
    def corrupted(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]: ...

    @staticmethod
    def failed(
        *,
        action: str,
        error: ExecutionError,
        warnings: tuple[WarningItem, ...] = (),
        next_action: NextAction | None = None,
        context: WorkflowContext | None = None,
        state: StateSnapshot | None = None,
    ) -> ExecutionResult[Never]: ...
```

## 6. Critérios Objetivos de Conclusão
1. `ExecutionResult[TOutput_co]` satisfaz `ResultProtocol[TOutput_co]` sob `mypy --strict` (com checagem estática explícita em bloco `if TYPE_CHECKING:` dentro de `execution.py`), não contém `schema_version` nem `exit_code` e não expõe métodos fábrica (`ok`, `blocked`, `corrupted`, `failed`) no próprio modelo.
2. O `@model_validator` de `ExecutionResult` rejeita `status == ResultStatus.OK` com `error is not None` e rejeita `status != ResultStatus.OK` com `error is None`.
3. `ExecutionResultFactory` (`app/results/factory.py`) constrói instâncias imutáveis de `ExecutionResult` via `ok`, `blocked`, `corrupted` e `failed` com `status` correto, `context` padrão `WorkflowContext()` e `state` padrão `NeutralState().to_snapshot()`.
4. Os helpers `is_ok`, `has_errors`, `has_warnings`, `has_error_code` e `violation_rules` retornam valores exatos para casos com e sem erro/violações/warnings.
5. Cobertura de 5 a 8 testes unitários em `tests/app/results/` com `ruff` e `mypy --strict` limpos.
