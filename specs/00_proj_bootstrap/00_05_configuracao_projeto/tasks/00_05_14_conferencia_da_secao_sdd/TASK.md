---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_13_conferencia_de_arquivos
allowed_existing_files: []
---

# Task 14: Conferência da seção do SDD

## 1. Objetivo
Conferir, em um arquivo só, a seção entre os marcadores e os dois comandos, e montar o acréscimo do que falta (seção 4.4 da [SPEC.md](../../SPEC.md)). Como o `AGENTS.md` e o `CLAUDE.md` se combinam é a task 15, que liga estas classes ao `CheckSetup`.

Unidade: `check_setup`, parte 2 de 4.

## 2. Código relacionado
- `src/py_sdd_toolkit/domain/project_setup/check_setup/dtos.py` (task 13): `SetupItem`, `UpdateFile` e `CreateFile`.
- `src/py_sdd_toolkit/utils/text.py` (task 07): `insert_text` e `append_block`.
- `AGENTS.md` (task 03): o original da seção.

## 3. Arquivos
```text
src/py_sdd_toolkit/domain/project_setup/check_setup/
├── sdd_section.py      # [C] lê: acha a seção, os comandos e o conflito
└── sdd_block.py        # [C] decide: o que falta e como acrescentar
tests/domain/project_setup/check_setup/
├── test_sdd_section.py # [C]
└── test_sdd_block.py   # [C]
```

## 4. Snippets

**Ler o arquivo.** A mesma classe extrai a seção original do `AGENTS.md` do bundle e a acha no arquivo da pessoa, então as duas leituras nunca divergem. Os comandos são procurados só fora dos marcadores. Marcador repetido, sem par ou invertido é `sdd_section_malformed`: não dá para saber onde a seção termina.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/sdd_section.py
@dataclass(frozen=True)
class SectionReading:
    """O que já existe do SDD em um arquivo."""

    start: int | None  # onde começa a seção; None: não há
    commands: Mapping[str, str]  # nome -> valor, só fora dos marcadores
    conflict: SetupItem | None = None


class SddSectionReader:
    """Lê um `AGENTS.md` ou `CLAUDE.md` e compara a seção com a original."""

    def __init__(self, original: str) -> None:
        start, end = _START.search(original), _END.search(original)
        if start is None or end is None:
            raise ValueError("O AGENTS.md do bundle não tem a seção do SDD.")
        self.section = original[start.start() : end.end()]
        self._body = original[start.end() : end.start()]
        self._first_line = original.count("\n", 0, start.end())

    def __call__(self, path: str, text: str) -> SectionReading:
        starts, ends = list(_START.finditer(text)), list(_END.finditer(text))
        if not starts and not ends:
            return SectionReading(start=None, commands=_find_commands(text))
        if len(starts) != 1 or len(ends) != 1 or ends[0].start() < starts[0].end():
            detail = f"Marcadores sem par ou fora de ordem: {len(starts)} START, {len(ends)} END."
            conflict = SetupItem.conflict(path, SetupRule.SDD_SECTION_MALFORMED, detail)
            return SectionReading(start=None, commands={}, conflict=conflict)
        start, end = starts[0], ends[0]
        return SectionReading(
            start=start.start(),
            commands=_find_commands(text[: start.start()] + text[end.end() :]),
            conflict=self._compare(path, text, start.end(), end.start()),
        )

    def _compare(self, path: str, text: str, start: int, end: int) -> SetupItem | None:
        difference = find_first_difference(self._body, text[start:end])
        if difference is None:
            return None
        offset = (self._first_line, text.count("\n", 0, start))
        return SetupItem.differs(path, SetupRule.SDD_SECTION_DIFFERS, difference, offset)
```

`offset` soma as linhas que vêm antes da seção, para o erro mostrar a linha do arquivo, e não a da seção.

**Montar o acréscimo.** Entra só o que falta. Com a seção já lá, os comandos entram logo antes dela; sem ela, tudo vai para o fim. `inherited` são os comandos que o outro arquivo já declara: o valor dele vale mais que o padrão e não gera aviso. Com `exists=False`, o resultado é um arquivo a criar, a partir do texto de `base`, que pode ser vazio ou o do `CLAUDE.md`.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/sdd_block.py
class SddBlockCheck:
    """Confere a seção e os comandos de um arquivo e monta o acréscimo."""

    def __call__(
        self, path: str, base: DecodedText, *, inherited: Mapping[str, str], exists: bool = True
    ) -> SetupItem:
        reading = self._read_section(path, base.text)
        if reading.conflict is not None:
            return reading.conflict
        missing = [name for name in COMMAND_NAMES if name not in reading.commands]
        if reading.start is not None and not missing and exists:
            return SetupItem.ok(path)
        content = self._add(base, reading.start, missing, inherited)
        if exists:
            reason = _describe(missing, has_section=reading.start is not None)
            change = UpdateFile(content=content, reason=reason)
            item = SetupItem.missing(path, reason, change)
        else:
            item = SetupItem.missing(path, "O arquivo não existe.", CreateFile(content=content))
        defaults = [name for name in missing if name not in inherited]
        return item.model_copy(
            update={"warnings": tuple(_warn_default(name, path) for name in defaults)}
        )

    def _add(
        self, base: DecodedText, start: int | None, missing: list[str], inherited: Mapping[str, str]
    ) -> bytes:
        values = {**DEFAULT_COMMANDS, **inherited}
        commands = "\n".join([_COMMENT, *(f"{name}: {values[name]}" for name in missing)])
        block = f"{commands}\n\n" if missing else ""
        if start is not None:
            return insert_text(base, start, block)
        return append_block(base, f"{block}{self._read_section.section}\n")
```

Para detalhar: `_START` e `_END`, os padrões dos marcadores; `_find_commands()`, que pega o valor depois dos dois-pontos; e os textos do motivo e do aviso.

## 5. Critérios de conclusão
- [ ] Seção igual e comandos declarados: `ok`, mesmo que os comandos tenham outro valor.
- [ ] Falta só um comando, só a seção ou tudo: entra só o que falta, no lugar descrito, e conferir o resultado dá `ok`.
- [ ] Comando que só aparece dentro dos marcadores não conta como declarado.
- [ ] Seção alterada dá `sdd_section_differs`, com o número da linha em cada arquivo. As diferenças que 4.3 ignora não contam.
- [ ] Marcador sem par, repetido ou fora de ordem dá `sdd_section_malformed`.
- [ ] Cada comando que entrou com o valor padrão gera o aviso dele; valor herdado não gera.
- [ ] Em UTF-8, UTF-8 com BOM, UTF-16 e Windows-1252, com `LF` e `CRLF`, os bytes que já existiam são iguais.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
