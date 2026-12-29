---
status: locked
---

# Plano de Testes — Task 04: Resposta de erro única

- **Arquivos:** `tests/cli/formatters/test_error.py` (novo, 4 testes) e `tests/test_main.py` (5 testes novos).
- **Total:** 9 testes, 14 casos com a parametrização.
- **Fase Red:** os testes 1 a 8 falham. O 9 é de comportamento que já existe e passa de primeira; a **quebra** que prova que ele detecta o erro está descrita nele.

**Mudança na fixture `run_cli`** (`tests/conftest.py`): dois parâmetros opcionais, cada um com a exceção a levantar. Sem eles, nada muda para os testes da task 02.
- `context_error`: falha na montagem do contexto, antes de haver comando.
- `composition_error`: falha na montagem do caso de uso `demo`, com o comando já conhecido e antes de o caso de uso executar.

**Envelope completo** quer dizer comparar o JSON inteiro com o esperado, as 10 chaves e os valores.

---

## Conversão (`build_error_result`)
Camada: unitário de `cli/formatters/`, sem doubles. Todos comparam o `ExecutionResult` inteiro com o esperado, salvo o 2 e o 3, que olham só os campos citados.

### 1. `test_application_error_keeps_its_own_fields` (3 casos)
- **Valida:** código, status, mensagem, violações, `log_path` e próxima ação do erro chegam ao resultado, com o comando informado.
- **Entrada:** `BlockedActionError` com todos os campos; `CorruptedStateError` com violação e próxima ação; `InternalApplicationError` com `log_path`.
- **Esperado:** resultado igual ao escrito à mão, com status `blocked`, `corrupted` e `error`.

### 2. `test_application_error_context_state_and_warnings_are_used`
- **Valida:** o que o caso de uso preencheu no erro vai para a resposta.
- **Entrada:** `BlockedActionError` com `context` de uma branch, `state` não neutro e um aviso.
- **Esperado:** `context`, `state` e `warnings` do resultado iguais aos do erro.

### 3. `test_empty_application_error_fields_fall_back_to_envelope_defaults`
- **Valida:** erro que ninguém preencheu não quebra a resposta.
- **Entrada:** `BlockedActionError` só com código e mensagem.
- **Esperado:** `context` vazio, `state` neutro e nenhum aviso.

### 4. `test_unexpected_exception_becomes_internal_error`
- **Valida:** exceção que não é `ApplicationError` vira erro interno.
- **Entrada:** `RuntimeError` com uma mensagem.
- **Esperado:** status `error`, código `INTERNAL_ERROR`, a mensagem da exceção e o resto no valor padrão.

## Campo `command` e traceback
Camada: ponta a ponta, por `main` e `main_agent`. Doubles: os da fixture `run_cli`.

### 5. `test_text_unexpected_error_outside_use_case_names_the_command`
- **Valida:** em texto, a falha inesperada fora do caso de uso responde com o comando chamado.
- **Entrada:** `sdd demo`, com `composition_error` igual a `RuntimeError`.
- **Esperado:** exit code `3`; `stdout` vazio; `stderr` com um só traceback, seguido do erro `INTERNAL_ERROR` de `demo`.

### 6. `test_json_unexpected_error_outside_use_case_names_the_command` (2 casos)
- **Valida:** o mesmo em JSON, nos dois modos.
- **Entrada:** a mesma falha em `sdd demo --json` e `sdd_agent demo`.
- **Esperado:** exit code `3`; `stdout` com o envelope completo, `command` `demo` e estado neutro; `stderr` com um só traceback.

### 7. `test_text_application_error_building_context_keeps_code_and_status`
- **Valida:** em texto, `ApplicationError` na montagem do contexto não vira erro interno nem gera traceback.
- **Entrada:** `sdd demo`, com `context_error` igual a `BlockedActionError` de código `CONFIG_MISSING`.
- **Esperado:** exit code `1`; `stdout` vazio; `stderr` só com `[BLOCKED] bootstrap`, o código e a mensagem.

### 8. `test_json_application_error_building_context_keeps_code_and_status` (2 casos)
- **Valida:** o mesmo em JSON, nos dois modos.
- **Entrada:** a mesma falha em `sdd demo --json` e `sdd_agent demo`.
- **Esperado:** exit code `1`; `stdout` com o envelope completo, `command` `bootstrap` e `CONFIG_MISSING`; `stderr` vazio.

### 9. `test_agent_without_valid_command_answers_as_agent` (2 casos, já passa)
- **Valida:** sem comando válido, o `sdd_agent` responde com `command` `agent`.
- **Entrada:** `sdd_agent` sem argumentos; `sdd_agent --input {}`.
- **Esperado:** exit code `1`; `command` `agent`; código `INVALID_ARGUMENT`; `stderr` vazio.
- **Quebra:** trocar o nome usado sem comando em `dispatchers/agent.py`.

---

## Testes antigos que saem
Os dois da seção 4 da `TASK.md`:
- `test_map_application_error_preserves_status_metadata_and_next_action`, em `test_emitters.py`: vira os testes 1 e 3.
- `test_cli_router_protocols_inheritance_thin_call_and_facade_boundaries`, em `test_router.py`: sai sem substituto.

Os imports que só eles usavam saem junto. Nenhum outro teste muda.

## O que já está coberto e não se repete
- **`command` `cli` no `sdd`:** `test_main.py`, em texto e em JSON.
- **Exceção comum na montagem do contexto (`bootstrap`, com traceback):** `test_main_entrypoints_handle_unexpected_bootstrap_failure`.
- **`ApplicationError` fora do caso de uso, com comando conhecido e sem traceback:** `test_dispatchers.py`, nos dois modos.
