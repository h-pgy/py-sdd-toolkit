---
status: draft
task_type: bugfix
spec_version: 5
depends_on:
  - 00_04_10_roteiro_unico_da_cli
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/cli/runner/runner.py
  - src/py_sdd_toolkit/cli/utils/__init__.py
  - src/py_sdd_toolkit/cli/utils/json.py
  - tests/cli/runner/test_runner.py
  - tests/cli/utils/test_utils.py
---

# Task 12: Falha ao escrever a resposta de erro

## 1. Objetivo
Corrigir o B1 do [REVIEW.md](../../REVIEW.md). A unidade é a borda `cli/`.

- **Hoje:** se a resposta de erro não pode ser escrita, a exceção escapa da CLI, sem envelope e com saída `1`, igual a `BLOCKED`.
- **Depois:** sai uma resposta `INTERNAL_ERROR`, com o comando certo e saída `3`. O erro original vai para `stderr`.

Reproduzido no `sdd_agent`:

| Caso | Por que falha |
|---|---|
| `stdout` em ASCII e ação inexistente (também em `sdd --json`) | A mensagem de erro tem acento |
| Byte inválido no nome da ação, com `stdout` em UTF-8 | O nome vai para `command` e não pode ser codificado |
| `Path` em `next_action.params` de um erro | O valor não vira JSON |

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/runner/runner.py:119`: `_respond`, em que a escrita do erro fica fora do `try`.
- `src/py_sdd_toolkit/cli/runner/runner.py:185`: `_write`, que continua igual.
- `src/py_sdd_toolkit/cli/formatters/error.py`: `build_error_result`, usado como está. Para exceção inesperada, ele não leva `next_action`, e por isso o `Path` some na segunda resposta.
- `tests/cli/runner/test_runner.py:272`: o mesmo problema no sucesso, já resolvido. Serve de modelo para os testes.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] seção 2: o que acontece quando a resposta de erro não pode ser escrita
src/py_sdd_toolkit/cli/
├── runner/runner.py                 # [A] _write_error, chamado por _respond
└── utils/
    ├── __init__.py                  # [A] exporta escape_non_ascii
    └── json.py                      # [A] escape_non_ascii
tests/cli/
├── runner/test_runner.py            # [A] os casos da seção 1
└── utils/test_utils.py              # [A] escape_non_ascii; fachada esperada ganha o nome novo
```

## 4. Testes que mudam
- `test_cli_utils_public_facade_exports_all_contracts`: a lista esperada ganha `escape_non_ascii`.

## 5. Snippets

**Última resposta.** `_respond` passa a chamar `_write_error` no lugar de `_write`. Se a primeira escrita falha, a falha vira a resposta, e o texto sai só em ASCII, que qualquer `stdout` aceita. O traceback impresso traz também o erro original, porque o Python encadeia as duas exceções. Se a segunda escrita também falhar, por exemplo com `stdout` fechado, não há onde responder, e a exceção sobe.

```python
# src/py_sdd_toolkit/cli/runner/runner.py
    def _write_error(
        self, command: str, exc: Exception, formatter: ResultFormatterProtocol, stream: TextIO
    ) -> int:
        """Escreve a resposta de erro. Se ela não puder ser escrita, responde essa falha."""
        try:
            return self._write(build_error_result(command, exc), formatter, stream)
        except Exception as failure:
            self._print_unexpected(failure)
            result = build_error_result(command, failure)
            stream.write(f"{escape_non_ascii(formatter(result))}\n")
            return resolve_exit_code(result.status)
```

**Texto só em ASCII.** Troca cada caractere fora do ASCII pelo escape `\uXXXX` do JSON. No envelope, esses caracteres só aparecem dentro de strings, então o JSON continua válido e quem o lê recebe o texto original. `backslashreplace` não serve: ele gera `\xe9`, que o JSON não aceita.

```python
# src/py_sdd_toolkit/cli/utils/json.py
def escape_non_ascii(text: str) -> str:
    return re.sub(r"[^\x00-\x7f]", lambda match: json.dumps(match.group())[1:-1], text)
```

Para detalhar: a troca em `_respond` e a frase do `architecture.md`.

## 6. Critérios de conclusão
- [ ] `stdout` em ASCII e ação inexistente, em `sdd --json` e em `sdd_agent`: um só envelope JSON válido, com `INTERNAL_ERROR`, o comando chamado e saída `3`.
- [ ] Byte inválido no nome da ação, no `sdd_agent` com `stdout` em UTF-8: o mesmo, e `command` lido do JSON é igual ao nome recebido.
- [ ] `Path` em `next_action.params` de um erro, no `sdd_agent`: o mesmo, com `next_action` vazio.
- [ ] Nos três casos, `stderr` traz o erro original.
- [ ] `escape_non_ascii` não muda texto ASCII, e `json.loads` recupera acento, emoji e byte inválido.
- [ ] Erro que pode ser escrito responde como antes, com acentos legíveis. As asserções dos testes que já existem não mudam, fora a da seção 4.
- [ ] Em `cli/runner/`, só `_respond` e `_write_error` têm `except`.
- [ ] A seção 2 do `architecture.md` diz o que acontece quando a resposta de erro não pode ser escrita.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 7. A conferir
- Com `stdout` em ASCII, um `BLOCKED` com acento na mensagem responde `INTERNAL_ERROR`, e o motivo do bloqueio fica só em `stderr`. É a mesma regra do sucesso que não pode ser escrito.
- O critério 12 da `SPEC.md` pede um só `try/except` que transforme exceção em resposta. `_write_error` é a proteção desse mesmo ponto, e só `_respond` a chama.
