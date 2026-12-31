---
status: locked
---

# Plano de Testes — Task 12: Falha ao escrever a resposta de erro

- **Arquivos:** `tests/cli/runner/test_runner.py` (5 testes novos) e `tests/cli/utils/test_utils.py` (2 novos e 1 reescrito).
- **Total:** 7 testes novos e 1 reescrito, 12 casos com a parametrização.
- **Fase Red:** falham os testes 1, 2, 3, 6 e 7. Os testes 4, 5 e 8 passam de primeira, porque o comportamento já existe ou entra com o stub; a **quebra** que prova que eles detectam o erro está descrita em cada um.
- **Doubles:** a ação `echo` e o `stdin` que falha se consultado, que já existem em `test_runner.py`. O `stdout` com codificação é um `TextIOWrapper` sobre bytes em memória, como no teste do sucesso que não pode ser escrito.
- **Código em `src/` nesta etapa:** só `escape_non_ascii` em `cli/utils/json.py`, com `NotImplementedError`, exportada na fachada. `runner.py` fica para a implementação: o defeito atual já faz os testes falharem.

---

## Roteiro (`CliRunner`)
Camada: contrato da borda, pelo `run()`.

Os testes 1 a 3 esperam o mesmo: saída `3`; em `stdout`, um só envelope JSON, com o comando chamado e o código `INTERNAL_ERROR`; em `stderr`, o erro original.

### 1. `test_error_that_stdout_cannot_encode_answers_internal_error` (2 casos: `sdd --json` e `sdd_agent`)
- **Valida:** erro com acento em `stdout` que só aceita ASCII ainda vira resposta.
- **Entrada:** ação `nao_existe`, com `stdout` em ASCII.
- **Esperado:** `command` `nao_existe`, e `ActionNotFoundError` em `stderr`.

### 2. `test_invalid_byte_in_action_name_answers_internal_error`
- **Valida:** o nome da ação volta inteiro, mesmo com um byte que UTF-8 não codifica.
- **Entrada:** `sdd_agent`, com a ação `echo\udcff` (como o Python entrega o byte `0xff` em `argv`) e `stdout` em UTF-8.
- **Esperado:** `command`, lido do JSON, igual ao nome recebido, e `ActionNotFoundError` em `stderr`.

### 3. `test_error_that_json_cannot_represent_answers_internal_error`
- **Valida:** valor que não vira JSON na próxima ação de um erro não derruba a resposta.
- **Entrada:** `sdd_agent echo`, bloqueada, com um `Path` em `next_action.params`.
- **Esperado:** `command` `echo`, `next_action` vazio, e `BlockedActionError` em `stderr`.

### 4. `test_error_that_can_be_written_keeps_accents_readable` (2 casos: `sdd --json` e `sdd_agent`)
- **Valida:** o escape só entra quando a primeira escrita falha.
- **Entrada:** ação `nao_existe`, com `stdout` em memória, que aceita acento.
- **Esperado:** saída `1`, `stderr` vazio e o texto "Ação não registrada" em `stdout`, sem passar pelo `json.loads`.
- **Quebra:** serializar o JSON com `ensure_ascii=True`.

### 5. `test_error_without_any_writable_stdout_is_raised`
- **Valida:** sem ter onde responder, a falha sobe e não é engolida.
- **Entrada:** `sdd_agent nao_existe`, com `stdout` fechado.
- **Esperado:** `ValueError`.
- **Quebra:** engolir a exceção da escrita em `_write`.

## Texto em ASCII (`escape_non_ascii`)
Camada: utilitário da borda, sem doubles.

### 6. `test_escape_non_ascii_keeps_ascii_text`
- **Valida:** texto ASCII sai igual, inclusive aspas, barra e quebra de linha, que já vêm escapadas do JSON.
- **Entrada:** o JSON de um texto com esses três caracteres.
- **Esperado:** o mesmo texto.

### 7. `test_escape_non_ascii_is_reversed_by_json` (3 casos: acento, emoji e byte inválido)
- **Valida:** o JSON escapado só tem ASCII e devolve o texto original.
- **Entrada:** `serialize_json` de `ação`, `😀` e `\udcff`.
- **Esperado:** resultado em ASCII, e `json.loads` igual ao original.

## Teste antigo que muda
### 8. `test_cli_utils_public_facade_exports_all_contracts`
- **Muda:** a lista esperada ganha `escape_non_ascii`, como diz a seção 4 da `TASK.md`.
- **Fase Red:** a exportação já entra com o stub, então ele passa. **Quebra:** tirar o nome do `__init__.py`.

## O que já está coberto e não se repete
- **Falha ao escrever o sucesso:** `test_success_that_stdout_cannot_encode_answers_internal_error`.
- **Erro comum em texto e em JSON, e traceback só em exceção inesperada:** `test_main.py` e os testes de binding em `test_runner.py`.
- **`except` só em `_respond` e `_write_error`, e a frase do `architecture.md`:** conferidos por comando e leitura na implementação.
