---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 01_gestao_de_erros
  - 03_modelos_e_contexto_estado
allowed_wiring_files:
  - src/py_sdd_toolkit/app/state/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 04: Estados Abstratos e Port de Validação em Duas Fases (`app/state/`)

## 1. Objetivo
Implementar a abstração comportamental de estado (`AbstractState` responsável por gerar seu próprio `StateSnapshot` via `to_snapshot()`, e `NeutralState`) e o contrato de validação em duas fases (`StateValidatorPort`: Fase 1 invariantes -> `CorruptedStateError`; Fase 2 pré-condições -> `BlockedActionError`), mantendo o pacote `app/state/` 100% desacoplado de estados concretos de `services/domain/state_machine/`.

## 2. Dependências Prévias
- `01_gestao_de_erros` (documenta e fornece `CorruptedStateError` e `BlockedActionError` esperados no contrato de validação).
- `03_modelos_e_contexto_estado` (fornece `WorkflowContext` e `StateSnapshot`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/state/models/context.py` — `WorkflowContext` (Task 03).
- `src/py_sdd_toolkit/app/state/models/snapshot.py` — `StateSnapshot` (Task 03).
- `src/py_sdd_toolkit/app/error_handling/exceptions.py` — `CorruptedStateError`, `BlockedActionError` (Task 01).
- `docs/references/architecture.md:19-24` — validação em duas fases (Fase 1 integridade -> `CORRUPTED`; Fase 2 pré-condições -> `BLOCKED`).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/state/base.py` — `AbstractState(ABC)` (`name: ClassVar[str]`, `is_neutral: ClassVar[bool] = False`, método abstrato `to_snapshot(self) -> StateSnapshot`) e `NeutralState(AbstractState)` (`name = "NEUTRAL"`, `is_neutral = True`).
  - `src/py_sdd_toolkit/app/state/ports.py` — `StateValidatorPort(Protocol)` com `validate_invariants(self, context: WorkflowContext) -> AbstractState` e `assert_preconditions(self, context: WorkflowContext, required_states: tuple[type[AbstractState], ...]) -> AbstractState`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/state/__init__.py` — reexportar `AbstractState`, `NeutralState` e `StateValidatorPort`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `AbstractState`, `NeutralState` e `StateValidatorPort`.

## 5. Contratos e Snippets de Referência

### `app/state/base.py`
```python
from abc import ABC, abstractmethod
from typing import ClassVar

from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot


class AbstractState(ABC):
    name: ClassVar[str]
    is_neutral: ClassVar[bool] = False

    @abstractmethod
    def to_snapshot(self) -> StateSnapshot: ...


class NeutralState(AbstractState):
    name: ClassVar[str] = "NEUTRAL"
    is_neutral: ClassVar[bool] = True

    def to_snapshot(self) -> StateSnapshot:
        return StateSnapshot(name=self.name, is_neutral=True)
```

### `app/state/ports.py`
```python
from typing import Protocol

from py_sdd_toolkit.app.state.base import AbstractState
from py_sdd_toolkit.app.state.models.context import WorkflowContext


class StateValidatorPort(Protocol):
    def validate_invariants(self, context: WorkflowContext) -> AbstractState: ...

    def assert_preconditions(
        self,
        context: WorkflowContext,
        required_states: tuple[type[AbstractState], ...],
    ) -> AbstractState: ...
```

## 6. Critérios Objetivos de Conclusão
1. `AbstractState` não pode ser instanciada diretamente sem implementar `to_snapshot()`.
2. `NeutralState().to_snapshot()` retorna `StateSnapshot(name="NEUTRAL", is_neutral=True, spec_state=None, task_state=None)`.
3. Subclasses concretas de `AbstractState` geram seu próprio `StateSnapshot` (incluindo `spec_state` e `task_state`) sem montagem externa.
4. Implementações *double* de `StateValidatorPort` satisfazem o protocolo estrutural sob `mypy --strict`, distinguindo Fase 1 (`CorruptedStateError`) e Fase 2 (`BlockedActionError`).
5. Cobertura de 5 a 7 testes unitários em `tests/app/state/` com `ruff` e `mypy --strict` limpos.
