---
approved: true
implemented: true
test_files:
  - path: "tests/app/error_handling/test_error_handling.py"
    hash: "14cab4d87da04fbb0840454051fa5fb2d0663e6f21f98af53a910e42eb07f6d7"
  - path: "tests/app/test_enums.py"
    hash: "869bc6c95b5cdb5f7f3fd77d165f413cf0d659f5a9b5075d37e1112fe794f6f4"
---

# Plano de Testes — Task 01: Gestão Central de Erros (`app/error_handling/`) e `ResultStatus`

- **Baseline da suíte antes da task:** baseline inicial sem testes prévios (`uv run pytest -q --tb=short --no-header` retornou exit code `5`).
- **Arquivo de teste alvo:** `tests/app/error_handling/test_error_handling.py` *(reorganizado na Task 20: asserções de `ResultStatus` extraídas para `tests/app/test_enums.py` após `R1` da Task 18)*
- **Total planejado:** 6 testes unitários/contrato (dentro da faixa de 5 a 8 testes definida na `TASK.md` e do teto de 10 da política anti-bloat).

---

## Casos de Teste

### 1. `test_result_status_and_error_code_catalog_are_exact`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ResultStatus` expõe exatamente os 4 valores semânticos e `ErrorCode` expõe exatamente os 16 códigos canônicos definidos na `SPEC.md`, ambos como `StrEnum`.
- **Entrada / Estado inicial:** Enumerações `ResultStatus` e `ErrorCode` importadas de `py_sdd_toolkit.app.results.status` e `py_sdd_toolkit.app.error_handling.codes`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `ResultStatus` contém exatamente `ok`, `blocked`, `corrupted` e `error` (como instâncias de `str`); `ErrorCode` contém exatamente os 16 códigos canônicos (`PROTECTED_BRANCH`, `BRANCH_MISMATCH`, `AMBIGUOUS_ACTIVE_SPEC`, `GATE_PRECONDITION_FAILED`, `SPEC_VERSION_OUTDATED`, `TEST_COUNT_OUT_OF_BOUNDS`, `TEST_HASH_MISMATCH`, `TESTS_FAILED`, `CHECK_FAILED`, `ARCH_VIOLATION`, `REFS_BROKEN`, `CONFIG_MISSING`, `INVALID_ARGUMENT`, `INVARIANT_VIOLATION`, `CYCLIC_TASK_DEPENDENCY`, `INTERNAL_ERROR`) sem sobras nem faltas.

### 2. `test_error_models_enforce_immutability_defaults_and_validation`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ErrorViolation` e `ExecutionError` são modelos Pydantic congelados (`frozen=True`), mantêm `violations` como `tuple`, aplicam valores padrão corretos e rejeitam mutação ou dados inválidos de forma fail-fast.
- **Entrada / Estado inicial:** Instanciação válida de `ErrorViolation` e `ExecutionError` (com e sem campos opcionais `violations` e `log_path`), tentativa de reatribuição de atributo em ambos os modelos e tentativa de instanciar `ExecutionError` com código inválido ou campo obrigatório ausente.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `ExecutionError` sem opcionais define `violations == ()` e `log_path is None`; quando recebe lista/tupla de `ErrorViolation`, armazena exatamente uma `tuple`; mutação de atributo em `ErrorViolation` ou `ExecutionError` lança `pydantic.ValidationError`; `ErrorCode` inválido ou campo ausente também lança `pydantic.ValidationError`.

### 3. `test_execution_error_json_serialization_is_deterministic`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `ExecutionError` serializa de forma determinística para estrutura JSON-compatível via Pydantic (`model_dump(mode="json")`).
- **Entrada / Estado inicial:** Instância de `ExecutionError` contendo `ErrorCode.INVALID_ARGUMENT`, mensagem descritiva, duas `ErrorViolation` e `log_path` preenchido.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** O dicionário gerado contém `code` como string `"INVALID_ARGUMENT"`, `message`, `violations` como lista de dicionários com chaves `rule`, `target` e `detail`, e `log_path` com o caminho informado.

### 4. `test_application_error_preserves_contract_attributes_and_exception_message`
- **Camada:** Unitário
- **O que valida:** Garante que `ApplicationError` herda de `Exception`, propaga `message` para `str(exc)` e preserva todos os atributos do contrato com seus valores padrão.
- **Entrada / Estado inicial:** Instanciação de `ApplicationError` primeiro apenas com os campos obrigatórios (`code`, `message`, `status`) e depois com todos os campos preenchidos (`violations`, `log_path` e um objeto placeholder para `next_action`).
- **Doubles / Fixtures / Mocks:** Nenhum (apenas valor simples/stub leve para `next_action` no caso completo).
- **Resultado esperado:** `isinstance(err, Exception)` é verdadeiro, `str(err) == message`, os padrões são `violations == ()`, `log_path is None` e `next_action is None`, e no caso completo todos os atributos informados são preservados intactos.

### 5. `test_specialized_application_errors_fix_status_and_default_codes`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` herdam de `ApplicationError` e fixam deterministicamente `status` e códigos padrão.
- **Entrada / Estado inicial:** Instanciação de `BlockedActionError` com `ErrorCode.GATE_PRECONDITION_FAILED` e `violations`; `CorruptedStateError` sem informar `code` (padrão) e com override para `ErrorCode.CYCLIC_TASK_DEPENDENCY`; e `InternalApplicationError` com mensagem e `log_path` opcional.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todas herdam de `ApplicationError`; `BlockedActionError` fixa `status == ResultStatus.BLOCKED`; `CorruptedStateError` fixa `status == ResultStatus.CORRUPTED` com `code == ErrorCode.INVARIANT_VIOLATION` por padrão e aceita override explícito; `InternalApplicationError` fixa `status == ResultStatus.ERROR` e `code == ErrorCode.INTERNAL_ERROR`, preservando `log_path`.

### 6. `test_error_handling_public_facade_excludes_domain_exceptions_and_circular_imports`
- **Camada:** Contrato
- **O que valida:** Garante que as fachadas públicas de `app.error_handling` e `app.results` exportam exclusivamente os contratos base da task, sem exceções específicas de domínio e sem erro de importação circular em runtime.
- **Entrada / Estado inicial:** Importação direta dos pacotes `py_sdd_toolkit.app.error_handling` e `py_sdd_toolkit.app.results` e inspeção de seus `__all__` e atributos públicos.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `app.error_handling.__all__` expõe exatamente `ErrorCode`, `ErrorViolation`, `ExecutionError`, `ApplicationError`, `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError`; `app.results.__all__` expõe `ResultStatus`; nenhum símbolo de exceção de domínio (`ActionNotFoundError`, `DuplicateActionError`, `SkillNotFoundError`, `DuplicateSkillError`, `IrreversibleCommandError`) existe em `app.error_handling`.
