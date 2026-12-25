---
approved: true
implemented: true
task_type: task
spec_version: 2
depends_on:
  - 00_01_01_gestao_de_erros
  - 00_01_03_modelos_e_contexto_estado
allowed_wiring_files:
  - src/py_sdd_toolkit/app/state/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 04: Port de Validação de Estado em Duas Fases (`app/state/ports.py`)

## 1. Objetivo
Implementar o contrato estrutural de validação em duas fases (`StateValidatorPort`: Fase 1 invariantes -> `CorruptedStateError`; Fase 2 pré-condições -> `BlockedActionError`), garantindo interoperabilidade com a hierarquia tipada (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`) e mantendo `app/state/` 100% desacoplado de estados concretos de `services/domain/state_machine/`.

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (documenta e fornece `CorruptedStateError` e `BlockedActionError` esperados no contrato de validação).
- `00_01_03_modelos_e_contexto_estado` (fornece `WorkflowContext`, `StateSnapshot`, `AbstractState`, `AbstractSpecState`, `AbstractTaskState` e `NeutralState`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/state/base.py` — `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState` (Task 03).
- `src/py_sdd_toolkit/app/state/models/context.py` — `WorkflowContext` (Task 03).
- `src/py_sdd_toolkit/app/state/models/snapshot.py` — `StateSnapshot` (Task 03).
- `src/py_sdd_toolkit/app/error_handling/exceptions.py` — `CorruptedStateError`, `BlockedActionError` (Task 01).
- `docs/references/architecture.md:19-24` — validação em duas fases (Fase 1 integridade -> `CORRUPTED`; Fase 2 pré-condições -> `BLOCKED`).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/state/ports.py` — `StateValidatorPort(Protocol)` com `validate_invariants(self, context: WorkflowContext) -> AbstractState` e `assert_preconditions(self, context: WorkflowContext, required_states: tuple[type[AbstractState], ...]) -> AbstractState`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/state/__init__.py` — reexportar `StateValidatorPort`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `StateValidatorPort`.

## 5. Contratos e Snippets de Referência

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
1. Implementações *double* de `StateValidatorPort` satisfazem o protocolo estrutural sob `mypy --strict`.
2. `validate_invariants(context)` valida Fase 1 lançando `CorruptedStateError` em estado corrompido ou retornando instância tipada de `AbstractState` (capaz de produzir `StateSnapshot` via `to_snapshot()`).
3. `assert_preconditions(context, required_states)` valida Fase 2 lançando `BlockedActionError` quando o estado atual não pertence a `required_states` ou retornando a instância tipada de `AbstractState` (`NeutralState`, `AbstractSpecState` ou `AbstractTaskState`).
4. `StateValidatorPort` está reexportado nas fachadas `app/state/__init__.py` e `app/__init__.py`.
5. Cobertura de 5 testes unitários em `tests/app/state/` com `ruff` e `mypy --strict` limpos.
