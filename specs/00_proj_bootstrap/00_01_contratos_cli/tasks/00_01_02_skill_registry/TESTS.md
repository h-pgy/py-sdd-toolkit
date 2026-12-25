---
approved: true
implemented: true
test_files:
  - path: "tests/app/registry/skills/test_skill_registry.py"
    hash: "1efe12374434fc4e90423bbe9e9cd61c96ac8be9dd6324339f08eb52697df1c4"
---

# Plano de Testes — Task 02: Submódulo de Registro de Skills (`app/registry/skills/`)

- **Baseline da suíte antes da task:** 6 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/registry/skills/test_skill_registry.py`
- **Total planejado:** 6 testes unitários/contrato (dentro da faixa de 5 a 8 testes definida na `TASK.md` e do teto de 10 da política anti-bloat).

---

## Casos de Teste

### 1. `test_skill_descriptor_enforces_immutability_and_field_validation`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `SkillDescriptor` é um modelo Pydantic congelado (`frozen=True`) que preserva `name` e `description`, rejeita mutação de atributos e valida campos obrigatórios de forma fail-fast.
- **Entrada / Estado inicial:** Instanciação válida de `SkillDescriptor` com `name` e `description`, tentativa de reatribuição de atributo na instância e tentativas de instanciar `SkillDescriptor` com campo obrigatório ausente ou tipo inválido.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A instância válida expõe `name` e `description` exatamente como informados; tentativa de mutação lança `pydantic.ValidationError`; instanciação com campo ausente ou inválido também lança `pydantic.ValidationError`.

### 2. `test_skill_exceptions_inherit_expected_hierarchy_and_codes`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `SkillNotFoundError` e `DuplicateSkillError` herdam das exceções base corretas de `app/error_handling/` e fixam deterministicamente `status`, `code` e mensagem contendo o nome da skill.
- **Entrada / Estado inicial:** Instanciação de `SkillNotFoundError("sdd-tdd")` e `DuplicateSkillError("sdd-planning")`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `SkillNotFoundError` é instância de `BlockedActionError`, fixa `status == ResultStatus.BLOCKED`, `code == ErrorCode.INVALID_ARGUMENT` e contém `"sdd-tdd"` na mensagem; `DuplicateSkillError` é instância de `InternalApplicationError`, fixa `status == ResultStatus.ERROR`, `code == ErrorCode.INTERNAL_ERROR` e contém `"sdd-planning"` na mensagem.

### 3. `test_skill_registry_registers_queries_lists_and_validates_skills`
- **Camada:** Unitário
- **O que valida:** Garante o fluxo principal de `SkillRegistry`: inicialização vazia, registro via `register`, consulta via `has` e `get`, listagem imutável via propriedade `skills` e validação bem-sucedida via `validate_skill`.
- **Entrada / Estado inicial:** Nova instância de `SkillRegistry` e dois `SkillDescriptor` distintos (`sdd-tdd` e `sdd-implementation`).
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Antes do registro, `registry.skills == ()` e `registry.has("sdd-tdd")` é `False`; após registrar ambos, `has()` retorna `True` para os nomes registrados e `False` para nome ausente, `get()` retorna o `SkillDescriptor` correspondente, `registry.skills` retorna uma `tuple` contendo exatamente os dois descritores registrados, e `validate_skill()` conclui sem lançar exceção.

### 4. `test_skill_registry_rejects_duplicate_registration_and_unknown_skills`
- **Camada:** Unitário
- **O que valida:** Garante que `SkillRegistry` bloqueia registro duplicado preservando o descritor original e falha semanticamente ao consultar ou validar uma skill não registrada.
- **Entrada / Estado inicial:** Instância de `SkillRegistry` com uma skill registrada (`sdd-tdd`), seguida de tentativa de registrar outro `SkillDescriptor` com o mesmo `name`, além de chamadas a `get("skill-inexistente")` e `validate_skill(SkillDescriptor(name="skill-inexistente", description="..."))`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** O registro duplicado lança `DuplicateSkillError` e mantém intacta a descrição do descritor originalmente registrado; tanto `get()` quanto `validate_skill()` para skill ausente lançam `SkillNotFoundError`.

### 5. `test_skill_registry_batch_setter_replaces_atomically_and_rejects_duplicates`
- **Camada:** Unitário
- **O que valida:** Garante que a atribuição em lote via `@skills.setter` aceita iteráveis arbitrários, substitui completamente o conjunto anterior e realiza validação atômica contra duplicidade sem corromper o estado prévio em caso de erro.
- **Entrada / Estado inicial:** Instância de `SkillRegistry` previamente populada com uma skill (`sdd-ideation`), seguida de substituição válida via gerador com duas novas skills (`sdd-tdd`, `sdd-review`) e, depois, tentativa de atribuição com lista contendo nomes duplicados (`sdd-tdd` repetido).
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Após a primeira atribuição em lote, apenas as novas skills existem no registro (`has("sdd-ideation")` é `False` e `skills` contém exatamente `sdd-tdd` e `sdd-review`); na atribuição com duplicata, lança `DuplicateSkillError` e preserva intacto o conjunto anterior (`sdd-tdd` e `sdd-review`).

### 6. `test_skill_registry_instances_are_isolated_and_public_facades_export_contracts`
- **Camada:** Contrato
- **O que valida:** Garante isolamento total entre instâncias distintas de `SkillRegistry` (ausência de estado global mutável) e verifica que as fachadas públicas de `app.registry.skills`, `app.registry` e `app` reexportam todos os contratos da task.
- **Entrada / Estado inicial:** Duas instâncias independentes de `SkillRegistry` (registrando uma skill apenas na primeira) e importação direta dos pacotes `py_sdd_toolkit.app.registry.skills`, `py_sdd_toolkit.app.registry` e `py_sdd_toolkit.app`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A skill registrada na primeira instância não aparece na segunda (`registry_b.skills == ()` e `registry_b.has(...)` é `False`); os pacotes `app.registry.skills`, `app.registry` e `app` expõem `SkillDescriptor`, `SkillRegistry`, `SkillNotFoundError` e `DuplicateSkillError` em seus respectivos `__all__` e namespaces públicos.
