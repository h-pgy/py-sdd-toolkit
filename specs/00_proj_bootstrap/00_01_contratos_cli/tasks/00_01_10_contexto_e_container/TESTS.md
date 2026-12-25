---
approved: true
implemented: true
test_files:
  - path: "tests/app/test_context.py"
    hash: "b45a62d31c3a489f53791a7b3ddb40408e6bf33caec9a26cc91f4952652080c9"
  - path: "tests/app/base/test_container.py"
    hash: "fb972b044142466084e6e8f07c019340020ce73696491f030497087f7fb8d2ce"
---

# Plano de Testes — Task 10: Contexto Compartilhado (`SharedContext`) e Container Base (`BaseContainer`)

- **Baseline da suíte antes da task:** 68 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/test_context_and_container.py` *(reorganizado na Task 20 / `R4`: dividido em `tests/app/test_context.py` e `tests/app/base/test_container.py`)*
- **Total planejado:** 6 testes unitários/contrato (dentro da faixa de 5 a 7 testes prevista na task e do teto máximo de 10 testes da política anti-bloat).

---

## Casos de Teste

### 1. `test_app_config_validates_coerces_path_sets_default_debug_and_enforces_immutability`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `AppConfig` aceita `project_root: Path` com `debug=False` por padrão, realiza coerção automática de `str` para `Path` via Pydantic, rejeita ausência de `project_root` e impede mutação após criação (`frozen=True`).
- **Entrada / Estado inicial:** Instanciação de `AppConfig` com `Path("/tmp/projeto")` omitindo `debug`, instanciação com `project_root="/tmp/outro"` e `debug=True`, tentativa de instanciar `AppConfig` sem `project_root`, e tentativa de reatribuir `debug` e `project_root` na instância criada.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A primeira instância preserva `project_root == Path("/tmp/projeto")` e `debug is False`; a segunda converte `project_root` para instância de `Path("/tmp/outro")` com `debug is True`; a instanciação sem `project_root` e as tentativas de mutação lançam `pydantic.ValidationError`.

### 2. `test_shared_context_defaults_aggregates_dependencies_and_enforces_immutability`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `SharedContext` é um dataclass imutável (`frozen=True`) com defaults `None` para dependências opcionais e agrega `config`, `state_validator`, `action_registry` e `skill_registry` por referência exata.
- **Entrada / Estado inicial:** Instanciação mínima de `SharedContext` passando apenas `AppConfig`, instanciação completa passando `AppConfig`, um fake de `StateValidatorPort`, um `ActionRegistry` real e um `SkillRegistry` real, seguida de tentativa de reatribuir `config` e `action_registry` na instância criada.
- **Doubles / Fixtures / Mocks:** `ActionRegistry` real (Task 09), `SkillRegistry` real (Task 02) e fake mínimo local de `StateValidatorPort`.
- **Resultado esperado:** Na instância mínima, `state_validator`, `action_registry` e `skill_registry` são `None`; na instância completa, todos os quatro atributos preservam exatamente as referências injetadas; qualquer tentativa de mutação lança `dataclasses.FrozenInstanceError`.

### 3. `test_shared_context_instances_are_isolated_without_global_state`
- **Camada:** Unitário
- **O que valida:** Garante ausência de estado global mutável compartilhado entre instâncias distintas de `SharedContext`.
- **Entrada / Estado inicial:** Duas instâncias independentes de `SharedContext`, cada uma construída com seu próprio `AppConfig`, `ActionRegistry` e `SkillRegistry`; registra-se uma ação e uma skill exclusivamente nos registros da primeira instância.
- **Doubles / Fixtures / Mocks:** `ActionRegistry` real (Task 09), `SkillRegistry` real (Task 02), modelo Pydantic mínimo e fábrica fake de `BaseOrchestrator`.
- **Resultado esperado:** A primeira instância reflete a ação e a skill registradas, enquanto a segunda preserva seu próprio `project_root` e mantém `action_registry.list_actions() == ()` e `skill_registry.skills == ()`.

### 4. `test_base_container_enforces_abstract_contract_and_builds_typed_orchestrator`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `BaseContainer` exige a implementação abstrata de `build()`, recebe e armazena `SharedContext` no `__init__`, e constrói instâncias tipadas de `BaseOrchestrator` usando as dependências do contexto.
- **Entrada / Estado inicial:** Tentativas de instanciar diretamente `BaseContainer` e uma subclasse parcial que não implementa `build()`, seguidas da instanciação de uma subclasse concreta `BaseContainer[TOrchestrator]` recebendo `SharedContext` e invocação de `build()`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseContainer`, `BaseOrchestrator` e `BaseUseCase` (incluindo uma subclasse incompleta de `BaseContainer`).
- **Resultado esperado:** As instanciações incompletas lançam `TypeError`; a subclasse concreta constrói e devolve uma instância de `BaseOrchestrator` cujo `execute()` opera sobre os dados oriundos de `SharedContext` e retorna `ExecutionResult` com `status == ResultStatus.OK`.

### 5. `test_action_descriptor_orchestrator_factory_integrates_with_shared_context_and_container`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que `ActionDescriptor.orchestrator_factory` integra-se diretamente com `SharedContext` e `BaseContainer.build()` sob `mypy --strict`, conectando catálogo de ações, injeção de dependências e execução de caso de uso.
- **Entrada / Estado inicial:** Um `SharedContext` completo com `AppConfig`, `ActionRegistry` e `SkillRegistry` contendo uma skill registrada e um `ActionDescriptor` cuja `orchestrator_factory` instancia uma subclasse concreta de `BaseContainer` e retorna `build()`; consulta-se o descritor no `ActionRegistry`, constrói-se o orquestrador com `descriptor.orchestrator_factory(shared_context)` e executa-se `orchestrator.execute(input_dto)`.
- **Doubles / Fixtures / Mocks:** `ActionRegistry` e `ActionDescriptor` reais (Task 09), `SkillRegistry` e `SkillDescriptor` reais (Task 02), subclasses mínimas locais de `BaseContainer`, `BaseOrchestrator`, `BaseUseCase` e modelo Pydantic mínimo de entrada.
- **Resultado esperado:** A construção via `orchestrator_factory(shared_context)` e a execução completam com `status == ResultStatus.OK`, `data` refletindo `shared_context.config.project_root` e o payload de entrada, e `next_action` validado contra os próprios `action_registry` e `skill_registry` fornecidos pelo `SharedContext`.

### 6. `test_public_facades_export_context_and_container_preserving_existing_app_exports`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas `app.base` e `app` reexportam respectivamente `BaseContainer` e (`AppConfig`, `SharedContext`, `BaseContainer`) em `__all__` por referência idêntica às definições canônicas, sem quebrar os exports preexistentes.
- **Entrada / Estado inicial:** Importação dos pacotes `py_sdd_toolkit.app.base` e `py_sdd_toolkit.app` e dos módulos canônicos `py_sdd_toolkit.app.context` e `py_sdd_toolkit.app.base.container`, inspecionando `__all__` e identidades de objeto.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `app.base.__all__` inclui `BaseContainer` por referência idêntica e preserva todos os exports preexistentes da Task 08; `app.__all__` inclui `AppConfig`, `SharedContext` e `BaseContainer` por referência idêntica e preserva todos os exports preexistentes das Tasks 01 a 09.
