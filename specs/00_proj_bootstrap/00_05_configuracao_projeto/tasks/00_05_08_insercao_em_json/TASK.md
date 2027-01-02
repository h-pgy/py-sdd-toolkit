---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 08: Inserção em JSON

## 1. Objetivo
Criar `utils/json_text.py`, que acrescenta itens a um JSON sem reformatar o que a pessoa escreveu. `json.dumps` do arquivo inteiro mudaria indentação, listas em uma linha e quebras (seção 4.4 da [SPEC.md](../../SPEC.md), "o resto não muda em nenhum byte").

Unidade: um módulo de `utils/`. Recebe e devolve `str`; encoding é com `utils/text.py`.

## 2. Código relacionado
Nenhum. Não confunda com `src/py_sdd_toolkit/cli/utils/json.py`, que serializa a resposta da CLI.

## 3. Arquivos
```text
src/py_sdd_toolkit/utils/
├── __init__.py                 # [C] vazio, se a pasta ainda não existir
└── json_text.py                # [C]
tests/utils/test_json_text.py   # [C]
```

## 4. Snippets
As duas funções públicas esperam um texto que `json.loads` já aceitou e em que os nomes do caminho levam a objetos e a uma lista. Quem chama confere isso antes, porque cada erro tem uma mensagem própria.

**Ir até a lista.** Anda pelo caminho até achar a lista e acrescenta os valores no fim. Se um nome do caminho falta, cria dali em diante: sem `permissions`, entra `"permissions": {"deny": [...]}`.

```python
# src/py_sdd_toolkit/utils/json_text.py
def add_member(text: str, key: str, value: Any) -> str:
    return _insert(text, _skip_space(text, 0), [(key, value)])


def extend_array(text: str, path: Sequence[str], values: Sequence[Any]) -> str:
    container = _skip_space(text, 0)
    for depth, key in enumerate(path):
        found = _find_member(text, container, key)
        if found is None:
            missing: Any = list(values)
            for name in reversed(path[depth + 1 :]):
                missing = {name: missing}
            return _insert(text, container, [(key, missing)])
        container = found
    return _insert(text, container, [(None, value) for value in values])
```

**Achar um nome.** O decodificador da stdlib pula cada valor e diz onde ele termina. Assim, chave ou aspas dentro de um texto não confundem a busca.

```python
# src/py_sdd_toolkit/utils/json_text.py
def _find_member(text: str, container: int, key: str) -> int | None:
    found = None
    index = _skip_space(text, container + 1)
    while text[index] != "}":
        name, index = _DECODER.raw_decode(text, index)
        index = _skip_space(text, _skip_space(text, index) + 1)  # passa pelo ":"
        if name == key:
            found = index  # chave repetida: vale a última, como em json.loads
        index = _skip_space(text, _DECODER.raw_decode(text, index)[1])
        if text[index] == ",":
            index = _skip_space(text, index + 1)
    return found
```

**Inserir.** O novo item segue o estilo do lugar: em uma linha se o objeto ou a lista está em uma linha; senão, com a indentação dos vizinhos e a quebra de linha do arquivo. Nada antes ou depois do ponto de inserção muda.

```python
# src/py_sdd_toolkit/utils/json_text.py
def _insert(text: str, container: int, entries: Sequence[tuple[str | None, Any]]) -> str:
    close = _DECODER.raw_decode(text, container)[1] - 1
    last = len(text[:close].rstrip())
    is_empty = last == container + 1
    if not is_empty and "\n" not in text[container:close]:
        inline = "".join(f", {_render(key, value, None)}" for key, value in entries)
        return text[:last] + inline + text[last:]

    newline = "\r\n" if "\r\n" in text else "\n"
    unit = _indent_unit(text)
    outer = _line_indent(text, container)
    inner = outer + unit if is_empty else _line_indent(text, _skip_space(text, container + 1))
    lines = ",".join(
        f"\n{_render(key, value, unit)}".replace("\n", newline + inner) for key, value in entries
    )
    if is_empty:
        return text[:last] + lines + newline + outer + text[close:]
    return text[:last] + "," + lines + text[last:]
```

Para detalhar: `_render()`, `_skip_space()`, `_line_indent()` e `_indent_unit()`, que usa dois espaços se o arquivo não tem indentação.

## 5. Critérios de conclusão
- [ ] O resultado, lido por `json.loads`, é o original mais os itens novos, no fim.
- [ ] Tirando o trecho inserido, o texto é idêntico ao original.
- [ ] Funciona com objeto e lista vazios, em uma linha e em várias, com tab, 2 ou 4 espaços, e com `CRLF`.
- [ ] Nome que falta no caminho é criado, em qualquer nível.
- [ ] Nome igual dentro de outro objeto, e chaves ou aspas dentro de texto, não confundem a busca.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
Em JSON que começa na mesma linha da chave e continua nas de baixo, o resultado é válido, mas a indentação do item novo pode ficar estranha. Não vale o código a mais.
