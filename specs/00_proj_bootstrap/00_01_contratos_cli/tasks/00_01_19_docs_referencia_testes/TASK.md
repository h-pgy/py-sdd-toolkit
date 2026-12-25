---
approved: true
implemented: true
task_type: docs
requires_tests: false
spec_version: 9
depends_on:
  - 00_01_15_skills_use_case_e_comandos
allowed_wiring_files:
  - docs/references/testing.md
allowed_existing_files: []
fast_track: false
---

# Task 19: Alinhamento da Referência de Testes com Contratos Atuais (`R5`)

## 1. Objetivo
Corrigir a divergência documental identificada em `R5` no [REVIEW.md](../../REVIEW.md), atualizando [docs/references/testing.md](../../../../docs/references/testing.md) para refletir os nomes reais das exceções de aplicação (`BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`) e o contrato vigente do envelope JSON ACI de 10 chaves definido na `SPEC.md` e em `docs/references/architecture.md`.

## 2. Dependências Prévias
- `00_01_15_skills_use_case_e_comandos` (documentação arquitetural e skills normativas já alinhadas).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `docs/references/testing.md:51-53` — seção `3. Isolamento, Doubles e Sandboxes` citando `InvalidWorkflowStateError`, `CorruptedWorkflowStateError` e envelope JSON ACI de 8 chaves.
- `docs/references/architecture.md:19-41` — fonte normativa com `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`, mapeamento de `exit_code` (`0/1/2/3`) e envelope JSON ACI de 10 chaves.

## 4. Escopo de Criação/Alteração da Task

```text
docs/references/
└── testing.md  # [A] Atualiza nomes de exceções (BlockedActionError,
                #     CorruptedStateError, InternalApplicationError) e
                #     envelope JSON ACI de 10 chaves na linha 53 (R5)
```

Arquivo listado em `allowed_wiring_files` (documentação de referência). Nenhum arquivo de código em `src/` ou de teste em `tests/` é alterado.

## 5. Contratos e Snippets de Referência

### `docs/references/testing.md` (Seção 3 — Testes de `app/` e `cli/`)
```markdown
- **Testes de `app/` e `cli/` (contrato):**
  - Validam orquestracao, `required_states`, mapeamento de excecoes (`BlockedActionError` -> exit code `1`, `CorruptedStateError` -> exit code `2`, `InternalApplicationError` -> exit code `3`) e o envelope JSON ACI de 10 chaves.
```

## 6. Critérios Objetivos de Conclusão
1. `docs/references/testing.md` não contém mais referências obsoletas a `InvalidWorkflowStateError`, `CorruptedWorkflowStateError` ou "envelope JSON ACI de 8 chaves".
2. `docs/references/testing.md` referencia corretamente `BlockedActionError` (`exit_code` `1`), `CorruptedStateError` (`exit_code` `2`), `InternalApplicationError` (`exit_code` `3`) e o envelope JSON ACI de 10 chaves, em total coerência com `docs/references/architecture.md`.
3. Task estritamente documental (`task_type: docs`, `requires_tests: false`): nenhum arquivo em `src/` ou `tests/` é criado ou alterado, `TESTS.md` não existe, todos os `test_hash` da spec permanecem íntegros, e `SDD_TEST_CMD` + `SDD_CHECK_CMD` permanecem 100% verdes.
