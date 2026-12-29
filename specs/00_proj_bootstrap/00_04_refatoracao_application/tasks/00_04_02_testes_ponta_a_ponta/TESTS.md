---
status: locked
---

# Plano de Testes — Task 02: Testes de ponta a ponta

- **Arquivos:** `tests/test_main.py` (testes) e `tests/conftest.py` (ação `demo` e fixture `run_cli`).
- **Total:** 9 testes, 18 casos com a parametrização.
- **Camada:** todos de ponta a ponta, por `main` e `main_agent`.
- **Testes antigos:** nenhum sai nem muda.
- **Fase Red:** o comportamento já existe, então os 9 passam de primeira. Cada um tem abaixo a **quebra** que prova que ele detecta o erro: aplicada em `src/`, vista falhar e desfeita, uma por vez.

**Doubles, os mesmos em todos:** a ação `demo`, com `BaseUseCase` e registro reais, um validador de estado falso e os três streams em memória. O estado que a ação exige se chama `DEMO` e não é neutro.

**Envelope completo** quer dizer comparar o JSON inteiro com o esperado, as 10 chaves e os valores, e não só a presença delas.

---

## Sucesso

### 1. `test_text_success_is_written_to_stdout`
- **Valida:** em texto, o sucesso sai em `stdout`.
- **Entrada:** `sdd demo`.
- **Esperado:** exit code `0`; `stdout` com `[OK] demo` e os dados; `stderr` vazio.
- **Quebra:** trocar o destino do sucesso em texto para `stderr`.

### 2. `test_json_success_writes_full_envelope` (2 casos)
- **Valida:** em JSON, o sucesso sai como envelope completo.
- **Entrada:** `sdd demo --json`; `sdd_agent demo --input` com um nome.
- **Esperado:** exit code `0`; envelope completo com estado `DEMO` e o nome recebido (`padrao` no `sdd`); `stderr` vazio.
- **Quebra:** devolver sempre o estado neutro no sucesso.

## Entrada do `sdd_agent`

### 3. `test_agent_input_follows_precedence` (3 casos)
- **Valida:** a ordem `--input`, pipe, `{}`.
- **Entrada:** só o pipe; `--input` e pipe com nomes diferentes; nenhum dos dois (pipe vazio).
- **Esperado:** `data` com o nome do pipe; com o nome do `--input`; com `padrao`.
- **Quebra:** uma por caso: ignorar o pipe, ler o pipe antes do `--input` e não usar `{}` quando o pipe vem vazio.

### 4. `test_agent_schema_forms_return_same_response` (2 casos)
- **Valida:** as duas formas de pedir o schema devolvem a mesma resposta.
- **Entrada:** `sdd_agent schema demo`; `sdd_agent demo --schema`.
- **Esperado:** as duas iguais ao mesmo envelope completo, com o JSON Schema da entrada em `data`; exit code `0`; `stderr` vazio. O schema esperado é escrito à mão, para que duas respostas de erro iguais não passem.
- **Quebra:** deixar de reconhecer uma das formas, uma por vez.

### 5. `test_agent_invalid_json_input_is_blocked`
- **Valida:** JSON inválido em `--input` é erro de argumento, não erro interno.
- **Entrada:** `sdd_agent demo --input` com um JSON incompleto.
- **Esperado:** exit code `1`; `status` `blocked`; `command` `demo`; código `INVALID_ARGUMENT`; `stderr` vazio.
- **Quebra:** deixar o erro de leitura do JSON subir sem conversão.

## Erros

### 6. `test_text_application_error_is_written_to_stderr` (2 casos)
- **Valida:** em texto, bloqueio e estado corrompido saem em `stderr`.
- **Entrada:** `sdd demo`, com a ação bloqueada e com o estado corrompido.
- **Esperado:** exit codes `1` e `2`; `stdout` vazio; `stderr` só com o status, o comando, o código e a mensagem.
- **Quebra:** trocar o destino do erro em texto para `stdout`.

### 7. `test_json_application_error_writes_full_envelope_to_stdout` (4 casos)
- **Valida:** em JSON, os mesmos erros saem em `stdout`.
- **Entrada:** bloqueio e estado corrompido, cada um em `sdd demo --json` e `sdd_agent demo`.
- **Esperado:** exit codes `1` e `2`; envelope completo, com `GATE_PRECONDITION_FAILED` e estado `DEMO` no bloqueio, e `INVARIANT_VIOLATION` e estado neutro no corrompido; `stderr` vazio.
- **Quebra:** trocar o destino do erro em JSON para `stderr`, em cada modo.

### 8. `test_text_unexpected_error_is_written_to_stderr_with_traceback`
- **Valida:** em texto, a exceção inesperada no caso de uso não suja `stdout`.
- **Entrada:** `sdd demo`, com a ação levantando `RuntimeError`.
- **Esperado:** exit code `3`; `stdout` vazio; `stderr` contém o traceback e o erro `INTERNAL_ERROR` de `demo`. Não compara o `stderr` inteiro.
- **Quebra:** não registrar o traceback.

### 9. `test_json_unexpected_error_writes_single_envelope_and_traceback` (2 casos)
- **Valida:** em JSON, a exceção inesperada deixa um único JSON em `stdout` e o traceback em `stderr`.
- **Entrada:** a mesma falha em `sdd demo --json` e `sdd_agent demo`.
- **Esperado:** exit code `3`; `stdout` inteiro é um só JSON, com as 10 chaves, `status` `error`, `command` `demo` e `INTERNAL_ERROR`; `stderr` contém o traceback. `context`, `state` e `warnings` ficam fora da comparação, porque a seção 4.2 da `SPEC.md` muda os três.
- **Quebra:** deixar a exceção subir do caso de uso, o que troca `command` por `bootstrap`.

---

## O que fica sem teste aqui
- **Argumento extra em `sdd demo`:** hoje é descartado, e a seção 4.2 da `SPEC.md` muda isso. Entra na task 09.
- **Terminal interativo no `sdd_agent`:** a fixture só simula pipe. `tests/cli/router/streams/test_streams.py` já cobre o terminal.
