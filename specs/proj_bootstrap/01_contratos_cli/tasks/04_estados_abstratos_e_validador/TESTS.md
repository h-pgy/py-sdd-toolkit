---
approved: true
implemented: true
test_files:
  - path: "tests/app/state/test_state_validator_port.py"
    hash: "166e9d210cae8a07880d715c5082df8294b50eb31e6ca33facb1f331ecbe1471"
---

# Plano de Testes — Task 04: Port de Validação de Estado em Duas Fases (`app/state/ports.py`)

- **Baseline da suíte antes da task:** 19 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/state/test_state_validator_port.py`
- **Total planejado:** 5 testes unitários/contrato (alinhado ao critério de 5 testes da `TASK.md` e à política anti-bloat).

---

## Casos de Teste

### 1. `test_state_validator_port_structural_contract_and_signatures`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `StateValidatorPort` é um protocolo estrutural (`typing.Protocol`) que declara `validate_invariants` e `assert_preconditions` com os parâmetros e anotações esperados, e que um double sem herança explícita satisfaz o protocolo sob tipagem estrita.
- **Entrada / Estado inicial:** Inspeção de `StateValidatorPort` (atributos de protocolo e assinaturas de `validate_invariants` e `assert_preconditions`) combinada com uma função consumidora tipada com `validator: StateValidatorPort` recebendo um double estrutural local.
- **Doubles / Fixtures / Mocks:** Double estrutural em memória que implementa `validate_invariants` e `assert_preconditions` sem herdar de `StateValidatorPort`.
- **Resultado esperado:** `StateValidatorPort` expõe os métodos esperados com os parâmetros `(self, context)` e `(self, context, required_states)`, e o consumidor tipado aceita o double estrutural sem erros em runtime ou sob `mypy --strict`.

### 2. `test_validate_invariants_phase_one_returns_typed_state_with_snapshot`
- **Camada:** Unitário
- **O que valida:** Garante o contrato do caminho de sucesso da Fase 1 (`validate_invariants`), retornando instâncias tipadas de `AbstractState` capazes de produzir `StateSnapshot` coerentes via `to_snapshot()`.
- **Entrada / Estado inicial:** Invocação de `validate_invariants(context)` com um `WorkflowContext` válido configurado para resolver respectivamente para `NeutralState`, uma subclasse concreta mínima de `AbstractSpecState` e uma subclasse concreta mínima de `AbstractTaskState`.
- **Doubles / Fixtures / Mocks:** Double de `StateValidatorPort` em memória e fakes locais mínimos herdando de `AbstractSpecState` e `AbstractTaskState`.
- **Resultado esperado:** Cada chamada retorna a instância tipada de `AbstractState` correspondente e a chamada a `to_snapshot()` no retorno produz um `StateSnapshot` imutável coerente com `name`, `is_neutral`, `spec_state` e `task_state`.

### 3. `test_validate_invariants_phase_one_raises_corrupted_state_error`
- **Camada:** Unitário
- **O que valida:** Garante o contrato do caminho de falha da Fase 1 (`validate_invariants`), sinalizando corrupção de integridade via `CorruptedStateError`.
- **Entrada / Estado inicial:** Invocação de `validate_invariants(context)` em um `WorkflowContext` marcado como corrompido no double do validador.
- **Doubles / Fixtures / Mocks:** Double de `StateValidatorPort` configurado para lançar `CorruptedStateError` com `ErrorCode.INVARIANT_VIOLATION`, `ResultStatus.CORRUPTED` e ao menos uma `ErrorViolation`.
- **Resultado esperado:** A chamada lança `CorruptedStateError` preservando o payload estruturado (`code == ErrorCode.INVARIANT_VIOLATION`, `status == ResultStatus.CORRUPTED` e violações preenchidas).

### 4. `test_assert_preconditions_phase_two_allows_required_states_and_blocks_disallowed`
- **Camada:** Unitário
- **O que valida:** Garante o contrato da Fase 2 (`assert_preconditions`), permitindo a execução quando o estado atual pertence a `required_states` e bloqueando com `BlockedActionError` quando não pertence.
- **Entrada / Estado inicial:** Invocações de `assert_preconditions(context, required_states)` cobrindo cenários permitidos (`NeutralState`, `AbstractSpecState` e `AbstractTaskState` presentes na tupla `required_states`) e um cenário negado (estado atual fora da tupla `required_states`).
- **Doubles / Fixtures / Mocks:** Double de `StateValidatorPort` em memória e fakes locais mínimos herdando de `AbstractSpecState` e `AbstractTaskState`.
- **Resultado esperado:** Nos cenários permitidos, retorna a instância tipada de `AbstractState` esperada; no cenário negado, lança `BlockedActionError` com `code == ErrorCode.GATE_PRECONDITION_FAILED` e `status == ResultStatus.BLOCKED`.

### 5. `test_state_validator_port_reexported_in_facades_and_isolated_from_domain`
- **Camada:** Contrato
- **O que valida:** Garante que `StateValidatorPort` é reexportado nas fachadas `py_sdd_toolkit.app.state` e `py_sdd_toolkit.app` e que `app/state/ports.py` permanece isolado de `services`, `results` e `registry`.
- **Entrada / Estado inicial:** Importação de `py_sdd_toolkit.app.state` e `py_sdd_toolkit.app`, combinada com inspeção estática via `ast` dos imports em `src/py_sdd_toolkit/app/state/ports.py`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `StateValidatorPort` consta em `__all__` e no namespace público de `py_sdd_toolkit.app.state` e `py_sdd_toolkit.app` apontando para o mesmo símbolo de `py_sdd_toolkit.app.state.ports`; nenhum import em `ports.py` referencia `py_sdd_toolkit.services`, `py_sdd_toolkit.app.results` ou `py_sdd_toolkit.app.registry`.
