---
approved: true
implemented: true
test_files:
  - path: "tests/app/registry/actions/test_action_registry.py"
    hash: "da403c31fe1a1d6d43a2f154106ca1b7e5c3bd248cdbc05b43f582b51bf0a65c"
---

# Plano de Testes — Task 09: Submódulo de Registro de Ações (`app/registry/actions/`)

- **Baseline da suíte antes da task:** 58 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/registry/actions/test_action_registry.py`
- **Total planejado:** 10 testes unitários/contrato (dentro do teto máximo de 10 testes da política anti-bloat).

---

## Casos de Teste

### 1. `test_action_descriptor_enforces_immutability_and_default_required_states`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionDescriptor` é um dataclass imutável (`frozen=True`) que preserva seus campos, adota `(NeutralState,)` como padrão para `required_states`, aceita tuplas de estados customizados e rejeita mutação de atributos.
- **Entrada / Estado inicial:** Instanciação de `ActionDescriptor` omitindo `required_states` (com um `BaseModel` mínimo e fábrica de orquestrador), instanciação com `required_states` contendo uma subclasse local de `AbstractSpecState`, e tentativa de reatribuir `action` na instância criada.
- **Doubles / Fixtures / Mocks:** Modelo Pydantic mínimo, subclasse local de `AbstractSpecState` e função fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** A primeira instância expõe `action`, `description`, `input_model`, `orchestrator_factory` e `required_states == (NeutralState,)`; a segunda preserva a tupla de estados customizada; a tentativa de mutação lança `dataclasses.FrozenInstanceError`.

### 2. `test_action_exceptions_inherit_expected_hierarchy_and_codes`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionNotFoundError` e `DuplicateActionError` herdam das exceções base corretas de `app/error_handling/` e fixam deterministicamente `status`, `code` e mensagem identificando a ação.
- **Entrada / Estado inicial:** Instanciação de `ActionNotFoundError("init")` e `DuplicateActionError("status")`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `ActionNotFoundError` é instância de `BlockedActionError`, fixa `status == ResultStatus.BLOCKED`, `code == ErrorCode.INVALID_ARGUMENT` e inclui `"init"` na mensagem; `DuplicateActionError` é instância de `InternalApplicationError`, fixa `status == ResultStatus.ERROR`, `code == ErrorCode.INTERNAL_ERROR` e inclui `"status"` na mensagem.

### 3. `test_action_registry_registers_queries_and_lists_actions`
- **Camada:** Unitário
- **O que valida:** Garante o fluxo principal do catálogo em `ActionRegistry`: inicialização vazia, registro via `register`, consulta via `has` e `get`, e listagem imutável em ordem de registro via `list_actions`.
- **Entrada / Estado inicial:** Nova instância de `ActionRegistry` e dois `ActionDescriptor` distintos (`"init"` e `"status"`).
- **Doubles / Fixtures / Mocks:** Modelos Pydantic mínimos e fábricas fake de `BaseOrchestrator`.
- **Resultado esperado:** Antes do registro, `list_actions() == ()` e `has("init")` é `False`; após registrar ambos, `has()` retorna `True` para as ações registradas e `False` para nome ausente, `get()` devolve o descritor correspondente e `list_actions()` retorna uma `tuple` contendo exatamente os dois descritores na ordem em que foram registrados.

### 4. `test_action_registry_rejects_duplicate_registration_and_unknown_actions`
- **Camada:** Unitário
- **O que valida:** Garante que `ActionRegistry` bloqueia registro duplicado preservando o descritor original e falha semanticamente ao consultar uma ação não registrada.
- **Entrada / Estado inicial:** Instância de `ActionRegistry` com a ação `"init"` registrada, seguida de tentativa de registrar outro `ActionDescriptor` com `action="init"` e descrição distinta, além de chamada a `get("acao-inexistente")`.
- **Doubles / Fixtures / Mocks:** Modelos Pydantic mínimos e fábricas fake de `BaseOrchestrator`.
- **Resultado esperado:** O registro duplicado lança `DuplicateActionError` e mantém intacta a descrição do descritor originalmente registrado; `get("acao-inexistente")` lança `ActionNotFoundError`.

### 5. `test_action_registry_generates_deterministic_input_schema_and_fails_for_unknown_action`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionRegistry.input_schema(action)` retorna exatamente o JSON Schema determinístico do `input_model` da ação registrada e lança `ActionNotFoundError` para ação não registrada.
- **Entrada / Estado inicial:** Instância de `ActionRegistry` com uma ação registrada cujo `input_model` possui campos tipados (obrigatório e opcional com valor padrão), consultada duas vezes via `input_schema()`, seguida de chamada a `input_schema("desconhecida")`.
- **Doubles / Fixtures / Mocks:** Modelo Pydantic mínimo e fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** Ambas as chamadas para a ação registrada retornam dicionários idênticos iguais a `input_model.model_json_schema()`, contendo `properties` e `required` esperados; a consulta por `"desconhecida"` lança `ActionNotFoundError`.

### 6. `test_action_registry_validates_internal_next_actions_and_satisfies_validator_port`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionRegistry.validate_next_action()` aceita ações internas registradas (`AGENT` e `HUMAN`), rejeita ações internas ausentes com `ActionNotFoundError` e satisfaz estruturalmente `NextActionValidatorPort` em integração com `NextActionValidator`.
- **Entrada / Estado inicial:** Instância de `ActionRegistry` (tipada como `NextActionValidatorPort` e acoplada a `NextActionValidator`) contendo a ação `"gate"` registrada, testada com `NextAction` interno para `"gate"` (`ActionActor.AGENT` e `ActionActor.HUMAN`) e com `NextAction` interno para `"desconhecida"`.
- **Doubles / Fixtures / Mocks:** Modelo Pydantic mínimo, fábrica fake de `BaseOrchestrator` e `NextActionValidator` real (Task 08).
- **Resultado esperado:** As ações internas registradas são aceitas sem erro tanto diretamente quanto via `NextActionValidator`; a ação interna `"desconhecida"` lança `ActionNotFoundError`.

### 7. `test_action_registry_validates_external_next_actions_for_human_and_rejects_agent`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionRegistry.validate_next_action()` aceita ações externas (`is_external=True`) atribuídas a `ActionActor.HUMAN` mesmo fora do catálogo e rejeita defensivamente ações externas atribuídas a `ActionActor.AGENT`.
- **Entrada / Estado inicial:** Instância de `ActionRegistry` vazia testada com: (a) `NextAction` externo (`is_external=True`, `action="git commit"`) com `ActionActor.HUMAN`; (b) `NextAction` externo construído defensivamente via `model_construct` com `ActionActor.AGENT`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** O caso (a) é aceito sem erro; o caso (b) lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT`.

### 8. `test_action_input_validator_accepts_valid_json_string_and_mapping_payloads`
- **Camada:** Unitário
- **O que valida:** Garante que `ActionInputValidator(descriptor, raw_payload)` parseia e valida corretamente payloads fornecidos como string JSON ou como `Mapping` (incluindo `MappingProxyType`), retornando instâncias tipadas de `descriptor.input_model`.
- **Entrada / Estado inicial:** Um `ActionDescriptor` com `input_model` contendo campo obrigatório e campo opcional com valor padrão, acionado via `ActionInputValidator()` com uma string JSON válida e com um `MappingProxyType` válido.
- **Doubles / Fixtures / Mocks:** Modelo Pydantic mínimo e fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** Ambas as chamadas retornam instâncias válidas de `descriptor.input_model` com os valores parseados e defaults corretamente preenchidos.

### 9. `test_action_input_validator_converts_invalid_json_and_schema_errors_to_blocked_violations`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionInputValidator` converte JSON malformado e falhas de `ValidationError` (campos ausentes, tipos inválidos, campos aninhados e raiz não-objeto) em `BlockedActionError(ErrorCode.INVALID_ARGUMENT)` com `ErrorViolation` estruturada por erro.
- **Entrada / Estado inicial:** `ActionInputValidator()` acionado contra um `ActionDescriptor` com modelo contendo campo obrigatório, campo inteiro e submodelo aninhado, testado com: (a) string JSON sintaticamente inválida; (b) `Mapping` omitindo campo obrigatório e passando tipo inválido em campo aninhado; (c) string JSON válida porém não-objeto (`"[]"`).
- **Doubles / Fixtures / Mocks:** Modelos Pydantic mínimos (principal e aninhado) e fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** Em (a), lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT` e exatamente 1 `ErrorViolation` de `rule == "invalid_json"` e `target == "input"`; em (b), lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT`, mensagem contendo o nome da ação e `violations` contendo os caminhos exatos dos campos (incluindo notação pontuada para o campo aninhado); em (c), lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT` e `ErrorViolation` usando fallback `target == "input"`.

### 10. `test_action_registry_instances_are_isolated_and_public_facades_export_contracts`
- **Camada:** Contrato
- **O que valida:** Garante ausência de estado global mutável entre instâncias distintas de `ActionRegistry` e verifica que as fachadas `app.registry.actions`, `app.registry` e `app` reexportam todos os contratos públicos da task preservando exports preexistentes.
- **Entrada / Estado inicial:** Duas instâncias independentes de `ActionRegistry` (registrando uma ação apenas na primeira) e importação dos pacotes `py_sdd_toolkit.app.registry.actions`, `py_sdd_toolkit.app.registry`, `py_sdd_toolkit.app` e dos módulos canônicos internos de `app/registry/actions/`.
- **Doubles / Fixtures / Mocks:** Modelo Pydantic mínimo e fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** A segunda instância permanece vazia (`list_actions() == ()` e `has(...)` é `False`); `app.registry.actions.__all__`, `app.registry.__all__` e `app.__all__` expõem `ActionDescriptor`, `ActionInputValidator`, `ActionRegistry`, `ActionNotFoundError` e `DuplicateActionError` por referência idêntica às definições canônicas, preservando todos os exports das tasks 01 a 08.
