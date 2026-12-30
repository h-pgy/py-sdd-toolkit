---
status: locked
---

# Plano de Testes — Task 08: Composer e registro de ações

- **Arquivos:** `tests/application/base/test_composer.py` (novo, 3 testes) e `tests/application/registry/actions/test_action_registry.py` (3 testes novos). O resto é teste antigo que acompanha o contrato.
- **Total:** 6 testes novos, 8 casos com a parametrização.
- **Fase Red:** os testes 2 a 6 falham, mais os antigos marcados com "Falha" nas tabelas. O 1 passa de primeira, porque a assinatura já traz o `@abstractmethod`; a **quebra** que prova que ele detecta o erro está descrita nele.
- **Doubles:** casos de uso e composers falsos, definidos nos próprios testes. Contexto e registros são reais.
- **Código em `src/` nesta etapa:**
  - `base/composer.py`: `BaseComposer` com `__init__` em `NotImplementedError` e `build()` abstrato.
  - `ActionDescriptor`: fica genérico na entrada (`TInput`); entra `composer`, saem `orchestrator_factory` e o campo `required_states`; `run()` e a property `required_states` em `NotImplementedError`.
  - `bootstrap.py`: `build_shared_context()` em `NotImplementedError`, ao lado de `SharedContextFactory`.
  - `registry.py`, `input_validator.py` e `executor.py`: só a anotação de `ActionDescriptor`, que agora pede o tipo da entrada.
  - O corpo de `executor.py`, `factory.py`, as fachadas, `container.py` e `orchestrator.py` ficam para a implementação. Até lá, o `mypy` aponta `orchestrator_factory` em `executor.py` e o `self._context` dos composers falsos, que o `__init__` de `BaseComposer` ainda não guarda.

---

## Composer (`BaseComposer`)
Camada: unitário de `application/base/`.

### 1. `test_composer_without_build_cannot_be_instantiated`
- **Valida:** quem não implementa `build()` não instancia.
- **Entrada:** `BaseComposer` e uma subclasse sem `build()`, com um contexto válido.
- **Esperado:** `TypeError` nos dois.
- **Quebra:** tirar o `@abstractmethod` de `build()`.

### 2. `test_composer_delivers_shared_context_to_use_case`
- **Valida:** o contexto recebido no `__init__` chega ao caso de uso.
- **Entrada:** contexto com um `project_root` próprio; o caso de uso falso devolve o `project_root` que recebeu.
- **Esperado:** `build().run()` devolve esse `project_root`.

### 3. `test_base_facade_exports_composer`
- **Valida:** a fachada de `base/` tem o contrato novo e não tem os antigos.
- **Esperado:** `__all__` é exatamente `BaseComposer`, `BaseUseCase`, `NextActionValidator`, `StatePreconditionValidator` e `UseCaseExecution`, e `BaseComposer` é a classe de `composer.py`.

## Descritor (`ActionDescriptor`)
Camada: unitário de `application/registry/actions/`.

### 4. `test_action_descriptor_run_returns_result_built_with_received_context`
- **Valida:** `run()` monta o caso de uso com o contexto de cada chamada e devolve o resultado dele.
- **Entrada:** o mesmo descritor, executado com dois contextos de `project_root` diferentes e o mesmo DTO.
- **Esperado:** cada `ExecutionResult` está em `ok` e traz o `project_root` do seu contexto e o valor do DTO.

### 5. `test_action_descriptor_run_lets_error_rise` (2 casos)
- **Valida:** o erro sobe como está, sem virar resposta nem outra exceção.
- **Entrada:** `RuntimeError` levantado no `build()`; o mesmo erro levantado no `_execute()`.
- **Esperado:** `run()` levanta o mesmo objeto.

### 6. `test_action_descriptor_reads_required_states_without_building` (2 casos)
- **Valida:** `required_states` vem da classe do caso de uso, sem montá-lo.
- **Entrada:** composer cujo `build()` levanta `AssertionError`, com um caso de uso que usa o padrão e outro que declara um estado próprio.
- **Esperado:** `(NeutralState,)` e a tupla própria.

---

## Testes antigos que mudam
Os da seção 4 da `TASK.md`.

### Saem
| Teste | Por quê |
|---|---|
| `test_container.py` e `test_orchestrator.py`, inteiros | Os contratos saem. O contexto que chega ao caso de uso fica nos testes 2 e 4; nada passar de uma execução para outra já está em `test_use_case.py` |
| `test_app_facade_exports_context_preserving_existing_app_exports` | Só verifica a fachada de `application/` |

### `tests/application/`
| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_action_descriptor_enforces_immutability_and_default_required_states` | Usa `composer`; os estados vão para o teste 6; vira `test_action_descriptor_stores_fields_and_is_immutable` | Passa |
| `test_shared_context_factory_creates_isolated_context_per_invocation` | Usa `build_shared_context()`; vira `test_build_shared_context_creates_isolated_context_per_invocation` | Falha |
| `test_shared_context_instances_are_isolated_without_global_state` | Registra um composer | Passa |
| `test_bootstrap_facade_and_layer_boundaries` | Perde a fachada; vira `test_bootstrap_respects_layer_boundaries` | Passa |
| Fachadas em `test_action_registry.py`, `test_skill_registry.py`, `test_use_case.py`, `test_commands.py`, `test_execution_result.py`, `test_result_models.py`, `test_base.py` e `test_state_validator_port.py` | Perdem só as linhas sobre `application` e `application.registry`; as da unidade ficam | Passa |
| Os que registram uma ação em `test_next_action.py`, `test_use_case.py` e `test_action_registry.py` | A factory falsa vira um composer falso | Passa |

### `tests/conftest.py`, `tests/test_main.py` e `tests/cli/router/`
As asserções não mudam.

| Teste | O que muda | Na fase Red |
|---|---|---|
| Os que usam `run_cli` | A fixture registra um composer e troca `build_shared_context` em `cli/runner/factory.py` | Falha |
| `test_main_entrypoints_handle_unexpected_bootstrap_failure` | Troca `build_shared_context` no mesmo módulo | Falha |
| Os de `test_router.py` e `test_dispatchers.py` que executam uma ação | O orquestrador falso vira um composer; a chamada anotada e o erro passam para o `_execute()` do caso de uso falso | Falha |

## O que já está coberto e não se repete
- **`input_model` igual à entrada do composer:** é verificação de tipo, sem efeito na execução. Quem acusa é o `mypy`, e o critério da `TASK.md` diz como conferir.
- **Ação com `composer` roda pela CLI nos dois modos:** `test_json_success_writes_full_envelope`, com a fixture nova.
- **O executor passa o seu contexto ao descritor:** `test_cli_action_executor_runs_pipeline_exposes_schema_and_propagates_errors`, que compara o contexto recebido.
- **Erro na montagem do contexto responde `bootstrap`:** os testes de `test_main.py` com `context_error`.
- **Fachadas vazias, nomes que saem e `architecture.md`:** os critérios da `TASK.md`, conferidos por comando na implementação.
