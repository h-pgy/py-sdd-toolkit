---
approved: true
implemented: true
test_files:
  - path: "tests/app/results/test_execution_result.py"
    hash: "f595e1cecf79a6ccc66314efd89d377acc6a571d7633f54859a9e0b5d347d125"
---

# Plano de Testes — Task 06: Protocolo de Resultado, `ExecutionResult` e `ExecutionResultFactory` (`app/results/`)

- **Baseline da suíte antes da task:** 30 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/app/results/test_execution_result.py`
- **Total planejado:** 6 testes unitários/contrato (dentro da faixa de 5 a 8 testes definida na `TASK.md` e do teto de 10 da política anti-bloat).

---

## Casos de Teste

### 1. `test_execution_result_model_defaults_immutability_and_separation_from_factory`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que o modelo `ExecutionResult` aplica os defaults corretos (incluindo `context` vazio e `state` neutro via `NeutralState().to_snapshot()`), preserva `data` tipado e campos opcionais, impõe imutabilidade (`frozen=True`), não contém `schema_version` nem `exit_code` e não mistura métodos fábrica (`ok`, `blocked`, `corrupted`, `failed`) no próprio modelo.
- **Entrada / Estado inicial:** Construção direta de `ExecutionResult(status=ResultStatus.OK, action="init")`; construção completa com `BaseModel` tipado em `data`, `warnings`, `next_action`, `context` e `state`; tentativa de reatribuição de `action` em instância existente e inspeção de `model_fields` e atributos de `ExecutionResult`.
- **Doubles / Fixtures / Mocks:** Um DTO mínimo `BaseModel` local no teste para exercitar o parâmetro genérico `TOutput_co`.
- **Resultado esperado:** A instância mínima tem `status == ResultStatus.OK`, `action == "init"`, `data is None`, `error is None`, `warnings == ()`, `next_action is None`, `context == WorkflowContext()`, `state.name == "NEUTRAL"` e `state.is_neutral is True`; a instância completa preserva todos os valores; reatribuição lança `pydantic.ValidationError`; `schema_version`, `exit_code`, `ok`, `blocked`, `corrupted` e `failed` não existem em `ExecutionResult`.

### 2. `test_execution_result_factory_builds_ok_and_failure_results_with_defaults`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ExecutionResultFactory` constrói instâncias imutáveis de `ExecutionResult` via `ok`, `blocked`, `corrupted` e `failed` com `ResultStatus` correspondente, defaults de `context` (`WorkflowContext()`) e `state` (`NeutralState().to_snapshot()`), e propagação fiel de `data`, `error`, `warnings`, `next_action`, `context` e `state`.
- **Entrada / Estado inicial:** Chamadas a `ExecutionResultFactory.ok` (mínima sem `data` e completa com `data` tipado e opcionais) e a `ExecutionResultFactory.blocked`, `ExecutionResultFactory.corrupted` e `ExecutionResultFactory.failed` com `ExecutionError` válido, variando argumentos padrão e opcionais.
- **Doubles / Fixtures / Mocks:** Um DTO mínimo `BaseModel` local no teste para `data` em `ok`; demais modelos (`ExecutionError`, `WarningItem`, `NextAction`, `WorkflowContext`, `NeutralState`) reais das tasks anteriores.
- **Resultado esperado:** `ok` retorna `ExecutionResult` com `status == ResultStatus.OK` e `error is None`; `blocked`, `corrupted` e `failed` retornam `ExecutionResult` com `status` respectivamente `BLOCKED`, `CORRUPTED` e `ERROR`, `data is None` e `error` preservado; todas preenchem `context` e `state` neutro quando omitidos, propagam opcionais quando fornecidos e retornam instâncias imutáveis.

### 3. `test_execution_result_enforces_status_error_invariant`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que o `@model_validator` de `ExecutionResult` rejeita `status == ResultStatus.OK` quando `error` não é `None`, e rejeita qualquer status não-OK (`BLOCKED`, `CORRUPTED`, `ERROR`) quando `error` é `None`.
- **Entrada / Estado inicial:** Instanciação direta de `ExecutionResult` com `status=ResultStatus.OK` e um `ExecutionError` preenchido; instanciações diretas com `status` em `BLOCKED`, `CORRUPTED` e `ERROR` passando `error=None`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todas as quatro construções inválidas lançam `pydantic.ValidationError`.

### 4. `test_execution_result_inspection_helpers_with_and_without_errors_and_warnings`
- **Camada:** Unitário
- **O que valida:** Garante o comportamento exato dos helpers `is_ok`, `has_errors`, `has_warnings`, `has_error_code` e `violation_rules` para resultados com e sem erros, violações e warnings.
- **Entrada / Estado inicial:** Três instâncias criadas via `ExecutionResultFactory`: (a) `ok` sem warnings; (b) `ok` com um `WarningItem`; (c) `blocked` com `ExecutionError` contendo duas `ErrorViolation` distintas (em ordem definida) e um `WarningItem`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Em (a): `is_ok is True`, `has_errors is False`, `has_warnings is False`, `has_error_code(ErrorCode.INVALID_ARGUMENT) is False` e `violation_rules() == ()`. Em (b): `is_ok is True`, `has_errors is False`, `has_warnings is True` e `violation_rules() == ()`. Em (c): `is_ok is False`, `has_errors is True`, `has_warnings is True`, `has_error_code` retorna `True` para o código do erro e `False` para outro `ErrorCode`, e `violation_rules()` retorna a tupla exata com as duas strings de regra na ordem original.

### 5. `test_result_protocol_defines_read_only_cli_agnostic_interface_and_structural_conformance`
- **Camada:** Contrato
- **O que valida:** Garante que `ResultProtocol` define exatamente o contrato somente leitura de 11 propriedades (`status`, `action`, `data`, `error`, `warnings`, `next_action`, `context`, `state`, `is_ok`, `has_errors`, `has_warnings`) sem `schema_version` nem `exit_code`, e que `ExecutionResult` satisfaz esse contrato em leitura.
- **Entrada / Estado inicial:** Inspeção da definição de `ResultProtocol` e passagem de uma instância de `ExecutionResult` para uma função consumidora tipada sobre `ResultProtocol` que lê todas as 11 propriedades.
- **Doubles / Fixtures / Mocks:** Função consumidora auxiliar simples no teste aceitando `ResultProtocol`.
- **Resultado esperado:** `ResultProtocol` declara todas as 11 propriedades esperadas, não declara `schema_version` nem `exit_code`, e o consumidor lê todos os valores da instância de `ExecutionResult` com fidelidade.

### 6. `test_public_facades_export_result_protocol_execution_result_and_factory_with_json_dump`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas `app.results` e `app` reexportam `ResultProtocol`, `ExecutionResult` e `ExecutionResultFactory` em `__all__` (preservando os exports existentes) e que `ExecutionResult` serializa via `model_dump(mode="json")` sem `schema_version` nem `exit_code`.
- **Entrada / Estado inicial:** Importação de `py_sdd_toolkit.app.results` e `py_sdd_toolkit.app`, verificação de seus atributos e listas `__all__`, e chamada a `model_dump(mode="json")` em um `ExecutionResult` criado via `ExecutionResultFactory.ok` com `data`, `warnings`, `next_action`, `context` e `state`.
- **Doubles / Fixtures / Mocks:** Um DTO mínimo `BaseModel` local no teste para `data`.
- **Resultado esperado:** Ambos os módulos expõem `ResultProtocol`, `ExecutionResult` e `ExecutionResultFactory` como atributos e em `__all__` sem remover exports anteriores; o dicionário serializado contém exatamente as chaves de domínio (`status`, `action`, `data`, `error`, `warnings`, `next_action`, `context`, `state`), converte `state` no formato JSON canônico de `StateSnapshot` e não contém `schema_version` nem `exit_code`.
