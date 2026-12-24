---
approved: true
implemented: true
test_files:
  - path: "tests/app/state/test_base.py"
    hash: "6eb2ea38aeb12bed103a9a21a65b6785fd38480db8548d06eea9ff7b58afb286"
  - path: "tests/app/state/models/test_state_models.py"
    hash: "e70685065116d5e69357a8770bf7466de2c520876143bda7a6394ace514c57ed"
---

# Plano de Testes — Task 03: Hierarquia Abstrata de Estados, Contexto e `StateSnapshot` (`app/state/`)

- **Baseline da suíte antes da task:** 12 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/state/test_state_models.py` *(reorganizado na Task 20: dividido em `tests/app/state/test_base.py` e `tests/app/state/models/test_state_models.py`)*
- **Total planejado:** 7 testes unitários/contrato (dentro da faixa de 6 a 8 testes definida na `TASK.md` e do teto de 10 da política anti-bloat).

---

## Casos de Teste

### 1. `test_abstract_state_hierarchy_cannot_be_instantiated_directly`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `AbstractState`, `AbstractSpecState` e `AbstractTaskState` são classes abstratas com `is_neutral` padrão `False` e não podem ser instanciadas diretamente nem por subclasses que omitam `to_snapshot()`.
- **Entrada / Estado inicial:** Tentativa de instanciação direta de `AbstractState()`, `AbstractSpecState()` e `AbstractTaskState()`, além de uma subclasse concreta de `AbstractSpecState` sem implementação de `to_snapshot()`.
- **Doubles / Fixtures / Mocks:** Subclasse dummy incompleta herdando de `AbstractSpecState`.
- **Resultado esperado:** Todas as tentativas de instanciação lançam `TypeError`; `AbstractSpecState` e `AbstractTaskState` são subclasses de `AbstractState` e herdam `is_neutral is False`.

### 2. `test_neutral_state_produces_typed_neutral_snapshot`
- **Camada:** Unitário
- **O que valida:** Garante que `NeutralState` define `name == "NEUTRAL"` e `is_neutral is True`, e produz um `StateSnapshot` tipado coerente via `to_snapshot()`.
- **Entrada / Estado inicial:** Instância de `NeutralState()` com invocação de `to_snapshot()`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `NeutralState.name == "NEUTRAL"`, `NeutralState.is_neutral is True`; `to_snapshot()` retorna uma instância de `StateSnapshot` cujo `state` é a própria instância de `NeutralState`, com `snapshot.name == "NEUTRAL"`, `snapshot.is_neutral is True`, `snapshot.spec_state is None` e `snapshot.task_state is None`.

### 3. `test_state_snapshot_accepts_typed_states_and_rejects_raw_strings_or_mismatched_types`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `StateSnapshot` aceita apenas instâncias tipadas (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`), expõe `name`/`is_neutral` derivados de `state` e rejeita `str` soltas ou subtipos trocados.
- **Entrada / Estado inicial:** Subclasses concretas mínimas de `AbstractSpecState` e `AbstractTaskState` usadas para construir um `StateSnapshot` válido; em seguida, tentativas inválidas passando `str` em `state`, `spec_state` ou `task_state`, passando `AbstractTaskState` em `spec_state` e passando `AbstractSpecState` em `task_state`.
- **Doubles / Fixtures / Mocks:** Fakes locais mínimos herdando de `AbstractSpecState` e `AbstractTaskState` implementando `to_snapshot()`.
- **Resultado esperado:** A construção tipada válida preserva as instâncias compostas e expõe `name` e `is_neutral` equivalentes aos de `state`; todas as tentativas com `str` soltas ou tipos trocados lançam `pydantic.ValidationError`.

### 4. `test_state_snapshot_enforces_neutral_invariant`
- **Camada:** Unitário
- **O que valida:** Garante que o validador de modelo de `StateSnapshot` impede combinar qualquer estado neutro (`is_neutral is True`) com `spec_state` ou `task_state` preenchidos.
- **Entrada / Estado inicial:** Tentativas de construir `StateSnapshot` com `state=NeutralState()` combinado apenas com `spec_state`, apenas com `task_state`, e com ambos preenchidos simultaneamente.
- **Doubles / Fixtures / Mocks:** Fakes locais mínimos herdando de `AbstractSpecState` e `AbstractTaskState`.
- **Resultado esperado:** Todas as três combinações inválidas lançam `pydantic.ValidationError` indicando violação da invariante de estado neutro.

### 5. `test_workflow_context_defaults_partial_values_and_dto_immutability`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `WorkflowContext` inicializa todos os campos como `None` por padrão, aceita preenchimento parcial ou completo, e que tanto `WorkflowContext` quanto `StateSnapshot` são imutáveis (`frozen=True`).
- **Entrada / Estado inicial:** Instanciação de `WorkflowContext()` sem argumentos, instanciação parcial (`branch` e `epic`), instanciação completa (`branch`, `epic`, `spec_dir`, `task_dir`), e tentativa de reatribuição de atributos em instâncias de `WorkflowContext` e `StateSnapshot`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `WorkflowContext()` tem todos os quatro campos iguais a `None`; instâncias parcial e completa preservam exatamente os valores informados; tentativas de mutação em `WorkflowContext` e `StateSnapshot` lançam `pydantic.ValidationError`.

### 6. `test_models_serialize_deterministically_to_canonical_json`
- **Camada:** Contrato
- **O que valida:** Garante que `StateSnapshot.model_dump(mode="json")` e `WorkflowContext.model_dump(mode="json")` produzem exatamente o formato JSON canônico da `SPEC.md`, convertendo estados compostos para suas strings `.name`.
- **Entrada / Estado inicial:** Um `StateSnapshot` neutro (`NeutralState().to_snapshot()`), um `StateSnapshot` não neutro com `spec_state` e `task_state` preenchidos, e instâncias de `WorkflowContext` (padrão e preenchida).
- **Doubles / Fixtures / Mocks:** Fakes locais mínimos herdando de `AbstractSpecState` e `AbstractTaskState`.
- **Resultado esperado:** O snapshot neutro serializa exatamente para as chaves `name` (`"NEUTRAL"`), `is_neutral` (`True`), `spec_state` (`None`) e `task_state` (`None`); o snapshot não neutro serializa para as mesmas 4 chaves com `is_neutral` igual a `False` e `spec_state`/`task_state` como strings correspondentes aos respectivos `.name`; `WorkflowContext` serializa deterministicamente para o dicionário com as chaves `branch`, `epic`, `spec_dir` e `task_dir`.

### 7. `test_public_facades_export_contracts_and_state_package_respects_layer_isolation`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas públicas de `app.state.models`, `app.state` e `app` reexportam todos os contratos da task em `__all__` e que nenhum módulo sob `app/state/` importa `results`, `registry` ou `services`.
- **Entrada / Estado inicial:** Importação dos pacotes `py_sdd_toolkit.app.state.models`, `py_sdd_toolkit.app.state` e `py_sdd_toolkit.app`, combinada com inspeção estática via `ast` dos imports em todos os arquivos `.py` sob `src/py_sdd_toolkit/app/state/`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `app.state.models` exporta `WorkflowContext` e `StateSnapshot`; `app.state` e `app` exportam `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext` e `StateSnapshot` em seus respectivos `__all__` e namespaces públicos; nenhum arquivo em `app/state/` contém imports referenciando `py_sdd_toolkit.app.results`, `py_sdd_toolkit.app.registry` ou `py_sdd_toolkit.services`.
