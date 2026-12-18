---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 03_comandos_e_ciclo_base_app
allowed_wiring_files:
  - src/py_sdd_toolkit/app/registry/__init__.py
  - src/py_sdd_toolkit/app/context.py
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 04: Registro Central de Ações (`ActionRegistry`) e Integração no `SharedContext`

## 1. Objetivo
Implementar `ActionDescriptor` e `ActionRegistry` em `app/registry/actions.py` para cadastro/consulta de ações, geração determinística de JSON Schema de `InputDTO`, validação fail-fast de payloads JSON/`Mapping` (convertendo falhas em `BlockedActionError(INVALID_ARGUMENT)` com `ErrorViolation` por campo) e validação de `NextAction`, além de conectar `action_registry` no `SharedContext`.

## 2. Dependências Prévias
- `03_comandos_e_ciclo_base_app` (fornece `SharedContext`, `BaseOrchestrator`, `BaseUseCase`, além de `exceptions.py`, `results/` e `state/` das Tasks 01–02).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/exceptions.py` — `DuplicateActionError`, `ActionNotFoundError`, `BlockedActionError` (Task 01).
- `src/py_sdd_toolkit/app/results/` — `ErrorCode`, `ErrorViolation`, `ActionActor`, `NextAction` (Task 01).
- `src/py_sdd_toolkit/app/state/` — `AbstractState`, `NeutralState` (Task 02).
- `src/py_sdd_toolkit/app/context.py` — `SharedContext` (Task 03).
- `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator` (Task 03).
- `src/py_sdd_toolkit/app/registry/__init__.py` — fachada existente de `app.registry` (Task 01).

## 4. Escopo de Criação/Alteração da Task
- **Novo arquivo:**
  - `src/py_sdd_toolkit/app/registry/actions.py` — `ActionDescriptor(BaseModel)` (`frozen=True`, `action`, `description`, `input_model`, `orchestrator_factory`, `required_states`) e `ActionRegistry` (`register`, `get`, `has`, `list_actions`, `input_schema`, `validate_input`, `validate_next_action`).
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/registry/__init__.py` — reexportar `ActionDescriptor` e `ActionRegistry`.
  - `src/py_sdd_toolkit/app/context.py` — adicionar o campo opcional `action_registry: ActionRegistry | None = None` em `SharedContext`.
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `ActionDescriptor` e `ActionRegistry`.

## 5. Critérios Objetivos de Conclusão
1. `ActionRegistry` registra, consulta e lista `ActionDescriptor` sem estado global mutável, lançando `DuplicateActionError` em duplicidade e `ActionNotFoundError` em ação inexistente.
2. `input_schema(action)` retorna o JSON Schema determinístico gerado por `descriptor.input_model.model_json_schema()`.
3. `validate_input(action, raw_payload)` aceita `str` JSON ou `Mapping` válidos retornando a instância tipada de `input_model`, e converte JSON malformado ou `ValidationError` em `BlockedActionError(ErrorCode.INVALID_ARGUMENT)` populando `ErrorViolation` por campo inválido.
4. `validate_next_action(next_action)` rejeita com `ActionNotFoundError` ações internas (`is_external=False`) não registradas e aceita ações externas (`is_external=True`) atribuídas a `ActionActor.HUMAN` sem exigir registro.
5. `SharedContext` aceita `action_registry` e `ActionRegistry` integra-se diretamente ao `BaseUseCase` sob `mypy --strict`.
6. Cobertura de 5 a 10 testes unitários em `tests/app/registry/` com `ruff` e `mypy --strict` limpos.
