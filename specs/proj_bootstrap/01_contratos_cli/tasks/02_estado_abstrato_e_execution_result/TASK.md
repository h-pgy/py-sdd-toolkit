---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 01_excecoes_skills_e_modelos_resultado
allowed_wiring_files:
  - src/py_sdd_toolkit/app/results/__init__.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 02: Gancho Abstrato de Estado (`app/state/`) e `ExecutionResult` / `ResultProtocol`

## 1. Objetivo
Implementar o gancho abstrato de máquina de estados (`StateSnapshot`, `AbstractState` responsável por gerar seu próprio `StateSnapshot` via `to_snapshot()`, `NeutralState` e `StateValidatorPort`) e completar o pacote `app/results/` com o protocolo agnóstico `ResultProtocol[TOutput_co]` e a implementação tipada `ExecutionResult[TOutput]`.

## 2. Dependências Prévias
- `01_excecoes_skills_e_modelos_resultado` (fornece `ResultStatus`, `ErrorCode`, `ExecutionError`, `ErrorViolation`, `WarningItem`, `NextAction`, `WorkflowContext` e exceções `CorruptedStateError`/`BlockedActionError`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/results/enums.py` — `ResultStatus`, `ErrorCode` (criado na Task 01).
- `src/py_sdd_toolkit/app/results/models.py` — `ExecutionError`, `WarningItem`, `NextAction`, `WorkflowContext` (criado na Task 01).
- `src/py_sdd_toolkit/app/exceptions.py` — `CorruptedStateError`, `BlockedActionError` (criado na Task 01).
- `docs/references/architecture.md:19-24` — validação em duas fases (Fase 1 integridade -> `CORRUPTED`; Fase 2 pré-condições -> `BLOCKED`).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/state/__init__.py` — fachada do subpacote `app.state` (`__all__`).
  - `src/py_sdd_toolkit/app/state/models.py` — `StateSnapshot(BaseModel)` (`frozen=True`, campos `name`, `is_neutral`, `spec_state`, `task_state`).
  - `src/py_sdd_toolkit/app/state/base.py` — `AbstractState(ABC)` (com `name: ClassVar[str]`, `is_neutral: ClassVar[bool] = False`, `to_snapshot(self) -> StateSnapshot`) e `NeutralState(AbstractState)`.
  - `src/py_sdd_toolkit/app/state/ports.py` — `StateValidatorPort(Protocol)` com `validate_invariants(context) -> AbstractState` e `assert_preconditions(context, required_states) -> AbstractState`.
  - `src/py_sdd_toolkit/app/results/protocol.py` — `ResultProtocol(Protocol[TOutput_co])` somente leitura, sem `schema_version` nem `exit_code`.
  - `src/py_sdd_toolkit/app/results/execution.py` — `ExecutionResult(BaseModel, Generic[TOutput])` imutável implementando `ResultProtocol[TOutput]`, com `@model_validator` de invariante `status`/`error`, fábricas (`ok`, `blocked`, `corrupted`, `failed`) e helpers (`is_ok`, `has_errors`, `has_warnings`, `has_error_code`, `violation_rules`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/results/__init__.py` — reexportar `ResultProtocol` e `ExecutionResult`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar símbolos públicos de `app.state` e `app.results`.

## 5. Critérios Objetivos de Conclusão
1. `NeutralState().to_snapshot()` retorna `StateSnapshot(name="NEUTRAL", is_neutral=True, spec_state=None, task_state=None)`, e subclasses concretas de `AbstractState` geram seu próprio `StateSnapshot`.
2. `StateValidatorPort` define o contrato tipado de validação em duas fases sem acoplar nenhum estado concreto de `services/domain/state_machine/`.
3. `ExecutionResult[TOutput]` satisfaz `ResultProtocol[TOutput]` sob `mypy --strict` e não contém `schema_version` nem `exit_code`.
4. O validador de `ExecutionResult` rejeita `status == OK` com `error is not None` e rejeita `status != OK` com `error is None`.
5. Fábricas (`ok`, `blocked`, `corrupted`, `failed`) e helpers (`is_ok`, `has_errors`, `has_warnings`, `has_error_code`, `violation_rules`) operam corretamente sobre instâncias imutáveis.
6. Cobertura de 5 a 10 testes unitários em `tests/app/` com `ruff` e `mypy --strict` limpos.
