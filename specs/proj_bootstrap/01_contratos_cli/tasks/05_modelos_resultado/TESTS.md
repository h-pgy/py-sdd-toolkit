---
approved: true
implemented: true
test_files:
  - path: "tests/app/results/models/test_result_models.py"
    hash: "4fbb6ae8a71a0c7a9c05bcb34f7bd4d18f58e3d4e9b1d1ddaf40d0aa23764c79"
  - path: "tests/app/test_enums.py"
    hash: "869bc6c95b5cdb5f7f3fd77d165f413cf0d659f5a9b5075d37e1112fe794f6f4"
---

# Plano de Testes — Task 05: Submódulo de Modelos de Resultado (`app/results/models/`)

- **Baseline da suíte antes da task:** 24 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/results/models/test_result_models.py` *(reorganizado na Task 20: teste de `ActionActor` extraído para `tests/app/test_enums.py` após `R1` da Task 18)*
- **Total planejado:** 6 testes unitários/contrato (dentro da faixa de 5 a 7 testes definida na `TASK.md` e do teto de 10 da política anti-bloat).

---

## Casos de Teste

### 1. `test_warning_item_defaults_optional_target_and_enforces_immutability`
- **Camada:** Unitário
- **O que valida:** Garante que `WarningItem` define `target=None` por padrão, aceita `target` explícito, serializa deterministicamente para JSON e rejeita mutação de atributos (`frozen=True`).
- **Entrada / Estado inicial:** Instanciação de `WarningItem` apenas com `code` e `message`; instanciação adicional com `target` informado; chamada a `model_dump(mode="json")` e tentativa de reatribuição de `message` em uma instância existente.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A primeira instância possui `target is None`; a segunda preserva `code`, `message` e `target` exatamente como informados; `model_dump(mode="json")` produz o dicionário com as chaves `code`, `message` e `target`; a tentativa de reatribuição lança `pydantic.ValidationError`.

### 2. `test_action_actor_exposes_exact_canonical_members`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ActionActor` é um `StrEnum` contendo exatamente os membros canônicos `AGENT` (`"agent"`) e `HUMAN` (`"human"`).
- **Entrada / Estado inicial:** Inspeção dos membros, nomes e valores de `ActionActor`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `ActionActor` é subclasse de `StrEnum`, possui exatamente 2 membros (`AGENT` com valor `"agent"` e `HUMAN` com valor `"human"`), e cada membro compara igual à sua respectiva string.

### 3. `test_next_action_defaults_and_immutability_of_fields_and_params`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante os valores padrão de `NextAction`, a imutabilidade dos atributos do modelo (`frozen=True`), o congelamento de `params` em `MappingProxyType` e o isolamento contra mutação posterior do dicionário de entrada.
- **Entrada / Estado inicial:** Instanciação mínima de `NextAction` (`actor` e `action`); instanciação com um `dict` mutável em `params` seguida de alteração desse `dict` original; tentativa de mutação in-place em `next_action.params` e de reatribuição de `next_action.action`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** A instância mínima possui `params` vazio do tipo `MappingProxyType`, `skill is None` e `is_external is False`; a instância construída com `dict` mantém os valores originais inalterados mesmo após modificar o `dict` fonte; tentar atribuir uma chave em `next_action.params` lança `TypeError`; tentar reatribuir `next_action.action` lança `pydantic.ValidationError`.

### 4. `test_next_action_accepts_optional_typed_skill_descriptor`
- **Camada:** Unitário
- **O que valida:** Garante que `NextAction` aceita `skill` como instância tipada de `SkillDescriptor` ou `None` e rejeita valores de tipo incompatível (como string solta).
- **Entrada / Estado inicial:** Instanciação de `NextAction` com `skill=SkillDescriptor(name="sdd-tdd", description="Etapa TDD")`; instanciação com `skill=None`; tentativa inválida passando `skill="sdd-tdd"`.
- **Doubles / Fixtures / Mocks:** Nenhum (usa `SkillDescriptor` real da Task 02).
- **Resultado esperado:** A instância com `SkillDescriptor` preserva o objeto tipado em `skill`; a instância com `None` mantém `skill is None`; a tentativa com string solta lança `pydantic.ValidationError`.

### 5. `test_next_action_enforces_external_action_human_actor_invariant`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante a invariante de negócio de `NextAction`: `is_external=True` é permitido apenas para `ActionActor.HUMAN` e rejeitado para `ActionActor.AGENT`, enquanto `is_external=False` é aceito para ambos os atores.
- **Entrada / Estado inicial:** Instanciações de `NextAction` combinando `(ActionActor.HUMAN, is_external=True)`, `(ActionActor.AGENT, is_external=False)`, `(ActionActor.HUMAN, is_external=False)` e a combinação inválida `(ActionActor.AGENT, is_external=True)`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** As três primeiras combinações são construídas com sucesso preservando `actor` e `is_external`; a combinação `(ActionActor.AGENT, is_external=True)` lança `pydantic.ValidationError`.

### 6. `test_public_facades_export_result_models_and_next_action_serializes_to_json`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas públicas de `app.results.models`, `app.results` e `app` reexportam `WarningItem`, `ActionActor` e `NextAction` em `__all__`, e que `NextAction` preenchido (com `params` congelado e `SkillDescriptor`) serializa deterministicamente via `model_dump(mode="json")`.
- **Entrada / Estado inicial:** Importação dos módulos `py_sdd_toolkit.app.results.models`, `py_sdd_toolkit.app.results` e `py_sdd_toolkit.app`, e chamada a `model_dump(mode="json")` em uma instância completa de `NextAction` com `params` e `skill`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Os três módulos expõem `WarningItem`, `ActionActor` e `NextAction` tanto como atributos quanto em `__all__` (preservando os exports prévios de `app.results` e `app`); `model_dump(mode="json")` retorna um dicionário JSON-serializável com `actor` como string, `params` como `dict` equivalente, `skill` como dicionário `{name, description}` e `is_external` como booleano.
