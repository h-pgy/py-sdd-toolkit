---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 07: Texto de arquivo

## 1. Objetivo
Criar `utils/text.py`, que trata o arquivo da pessoa como texto sem perder os bytes dela (seções 4.3 e 4.4 da [SPEC.md](../../SPEC.md)): descobre o encoding, compara dois textos e acrescenta um trecho no mesmo formato.

Unidade: um módulo de `utils/`. Não conhece SDD.

## 2. Código relacionado
Nenhum. Usa só a stdlib.

## 3. Arquivos
```text
src/py_sdd_toolkit/utils/
├── __init__.py            # [C] vazio, se a pasta ainda não existir
└── text.py                # [C]
tests/utils/test_text.py   # [C]
```

## 4. Snippets

**O que as outras tasks usam.** `DecodedText` guarda o que é preciso para gravar de volta os mesmos bytes. `TextDifference` traz `None` no lado em que o texto já acabou.

```python
# src/py_sdd_toolkit/utils/text.py
class UnreadableTextError(ValueError): ...

@dataclass(frozen=True)
class DecodedText:
    text: str       # com as quebras de linha do arquivo
    encoding: str   # utf-8, utf-16-le, utf-16-be ou cp1252
    bom: bytes      # b"" se não há

@dataclass(frozen=True)
class TextDifference:
    line: int
    expected: str | None
    found: str | None

def decode_text(content: bytes) -> DecodedText: ...
def find_first_difference(expected: str, found: str) -> TextDifference | None: ...   # None: iguais
def insert_text(source: DecodedText, position: int, addition: str) -> bytes: ...
def append_block(source: DecodedText, block: str) -> bytes: ...
def encode_like(source: DecodedText, text: str) -> bytes: ...
```

**Descobrir o encoding.** O BOM decide, se houver. Sem ele, byte nulo só aparece em texto UTF-16, e a posição dos nulos diz a ordem dos bytes. Sem nulo, tenta UTF-8 e depois Windows-1252, nessa ordem, porque quase todo arquivo seria aceito como Windows-1252. Nulo no texto decodificado é sinal de arquivo binário. Se nada servir, levanta `UnreadableTextError`, e quem chama decide se é conflito.

```python
# src/py_sdd_toolkit/utils/text.py
def decode_text(content: bytes) -> DecodedText:
    bom, encoding = next(
        ((bom, name) for bom, name in _BOMS if content.startswith(bom)), (b"", "")
    )
    body = content[len(bom) :]
    for candidate in (encoding,) if encoding else _guess_encodings(body):
        try:
            text = body.decode(candidate)
        except UnicodeDecodeError:
            continue
        if "\0" not in text:
            return DecodedText(text=text, encoding=candidate, bom=bom)
    raise UnreadableTextError("O arquivo não é texto em UTF-8, UTF-16 nem Windows-1252.")


def _guess_encodings(body: bytes) -> tuple[str, ...]:
    if b"\0" not in body:
        return ("utf-8", "cp1252")
    nulls_in_odd = body[1::2].count(0)
    return ("utf-16-le",) if nulls_in_odd > body[::2].count(0) else ("utf-16-be",)
```

**Comparar.** Só some o que a seção 4.3 manda ignorar: tipo de quebra, espaço no fim da linha e quebras no fim do arquivo. Indentação e linha em branco no meio continuam contando. Não usa `splitlines()`, que quebraria também em caracteres raros, como `U+2028`.

```python
# src/py_sdd_toolkit/utils/text.py
def find_first_difference(expected: str, found: str) -> TextDifference | None:
    pairs = zip_longest(_comparable_lines(expected), _comparable_lines(found))
    for number, (expected_line, found_line) in enumerate(pairs, start=1):
        if expected_line != found_line:
            return TextDifference(line=number, expected=expected_line, found=found_line)
    return None


def _comparable_lines(text: str) -> list[str]:
    unified = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip(" \t") for line in unified.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines
```

**Acrescentar.** O texto novo ganha a quebra de linha mais usada no arquivo, e o resultado volta ao encoding e ao BOM dele. Como a leitura é estrita, gravar o resto de novo dá os mesmos bytes. `append_block` deixa uma linha em branco antes do bloco, sem repetir a que já existir.

```python
# src/py_sdd_toolkit/utils/text.py
def insert_text(source: DecodedText, position: int, addition: str) -> bytes:
    newline = _main_newline(source.text)
    text = source.text[:position] + addition.replace("\n", newline) + source.text[position:]
    return encode_like(source, text)


def append_block(source: DecodedText, block: str) -> bytes:
    text = source.text.replace("\r\n", "\n")
    gap = "\n\n"
    if not text or text.endswith("\n\n"):
        gap = ""
    elif text.endswith("\n"):
        gap = "\n"
    return insert_text(source, len(source.text), gap + block)


def _main_newline(text: str) -> str:
    crlf = text.count("\r\n")
    return "\r\n" if crlf > text.count("\n") - crlf else "\n"
```

Para detalhar: `encode_like()`, que junta o BOM ao texto codificado.

## 5. Critérios de conclusão
- [ ] UTF-8, UTF-8 com BOM, UTF-16 (LE e BE, com e sem BOM) e Windows-1252 são reconhecidos, com acentos.
- [ ] Arquivo binário e bytes inválidos em todos os encodings levantam `UnreadableTextError`. Arquivo vazio é texto.
- [ ] Cada variação ignorada em 4.3 dá `None`. Indentação, linha em branco no meio e linha a mais dão a primeira linha diferente, com os dois lados.
- [ ] Depois de acrescentar, os bytes que já existiam são iguais, em cada encoding, com `LF` e `CRLF`, no fim e no meio do texto.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
UTF-16 sem BOM só é reconhecido se tiver algum caractere comum (ASCII), como espaço ou quebra de linha. Na prática, todo arquivo tem.
