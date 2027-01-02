---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_07_texto_de_arquivo
allowed_existing_files: []
---

# Task 13: Conferência de arquivos

## 1. Objetivo
Criar a operação `domain/project_setup/check_setup/`, com o contrato da seção 4.6 da [SPEC.md](../../SPEC.md) e as três regras mais simples: arquivos do bundle, `guidelines/project/architecture.md` e `specs/`. As tasks 14, 15 e 16 acrescentam as outras regras.

Unidade: uma operação de domínio, parte 1 de 4.

## 2. Código relacionado
- `src/py_sdd_toolkit/utils/text.py` (task 07): `decode_text`, `find_first_difference` e `append_block`.
- `src/py_sdd_toolkit/integrations/bundle/` e `project_files/` (tasks 09 e 10): atendem os dois `Protocol`. Não são importados aqui.

## 3. Arquivos
```text
src/py_sdd_toolkit/domain/
├── __init__.py                 # [C] vazio, se a pasta ainda não existir
└── project_setup/
    ├── __init__.py             # [C] vazio, idem
    └── check_setup/
        ├── __init__.py         # [C] fachada: CheckSetup e os DTOs
        ├── dtos.py             # [C] contrato de 4.6 e as mudanças
        ├── protocols.py        # [C] BundleReader e ProjectReader
        ├── constants.py        # [C] pasta de destino de cada parte do bundle e textos fixos
        ├── path_check.py       # [C] o caminho serve? Vale antes de toda regra
        ├── bundle_file.py      # [C] regra de texto (4.3)
        ├── architecture_doc.py # [C] regra do architecture.md (4.2)
        └── service.py          # [C] CheckSetup: junta as regras
tests/domain/project_setup/check_setup/
├── conftest.py                 # [C] bundle e projeto falsos, em memória; servem às tasks 14 a 16
├── test_bundle_files.py        # [C]
├── test_architecture_doc.py    # [C]
└── test_specs_folder.py        # [C]
```

## 4. Snippets

**Contrato.** `path`, `status`, `rule` e `detail` são o que a `00_07` lê. Os três últimos campos são só desta ação. `change` já traz os bytes prontos, porque quem conferiu o arquivo é quem sabe o que falta nele. `warnings` e `differs_from_model` levam ao caso de uso o que ele não tem como descobrir sozinho.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/dtos.py
class SetupStatus(StrEnum): ...   # ok, missing, conflict
class SetupRule(StrEnum): ...     # as regras de conflito de 4.1, como bundle_file_differs

class CreateFile(BaseModel):      # todos frozen
    content: bytes

class UpdateFile(BaseModel):
    content: bytes                # o arquivo inteiro, já com o acréscimo
    reason: str

class CreateLink(BaseModel):
    target: str                   # relativo à pasta do symlink

class SetupItem(BaseModel):
    path: str
    status: SetupStatus
    rule: SetupRule | None = None
    detail: str | None = None
    change: CreateFile | UpdateFile | CreateLink | None = None
    warnings: tuple[SetupWarning, ...] = ()
    differs_from_model: bool = False   # só o architecture.md

    # atalhos, para cada regra dizer só o que achou
    def ok(cls, path) -> Self: ...
    def missing(cls, path, detail, change) -> Self: ...
    def conflict(cls, path, rule, detail) -> Self: ...
    def differs(cls, path, rule, difference, offset=(0, 0)) -> Self: ...   # primeira linha diferente dos dois lados
```

`SetupInfo` e `SetupWarning` têm `code` e `message`. `CheckSetupInput` e `CheckSetupOutput` são os da `SPEC.md`.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/protocols.py
class BundleReader(Protocol):
    def read_files(self) -> Mapping[str, bytes]: ...
    def read_file(self, name: str) -> bytes: ...


class ProjectReader(Protocol):
    def inspect(self, path: Path) -> PathKind: ...
    def resolve(self, path: Path) -> Path: ...
    def is_inside(self, path: Path, root: Path) -> bool: ...
    def is_symlink(self, path: Path) -> bool: ...
    def same_place(self, first: Path, second: Path) -> bool: ...
    def is_empty(self, directory: Path) -> bool: ...
    def read(self, path: Path) -> bytes: ...
```

**O caminho serve?** Roda antes de toda regra. `expected` diz se ali deveria haver arquivo ou pasta. Caminho que não existe passa: quem decide o que criar é a regra.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/path_check.py
class PathCheck:
    """Devolve o conflito do caminho, se ele não é o que deveria ser."""

    def __call__(self, root: Path, path: str, *, expected: PathKind) -> SetupItem | None:
        kind = self._files.inspect(root / path)
        if kind == "unusable":
            return SetupItem.conflict(path, SetupRule.UNEXPECTED_PATH, _UNUSABLE)
        if not self._files.is_inside(root / path, root):
            return SetupItem.conflict(path, SetupRule.PATH_OUTSIDE_PROJECT, _OUTSIDE)
        if kind not in ("missing", expected):
            return SetupItem.conflict(path, SetupRule.UNEXPECTED_PATH, _WRONG_KIND[expected])
        return None
```

**Regra de texto.** Falta: cria. Texto diferente: conflito, com a primeira linha diferente. Texto igual em UTF-16 ou Windows-1252: regrava com o original, senão o Python não executaria `block_git_writes.py`. Arquivo que nenhum encoding lê também é diferente do original, e não `unreadable_text`, que é só para arquivo que receberia acréscimo.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/bundle_file.py
class BundleFileCheck:
    """Compara um arquivo do projeto com o original do bundle."""

    def __call__(self, root: Path, path: str, original: bytes) -> SetupItem:
        conflict = self._check_path(root, path, expected="file")
        if conflict is not None:
            return conflict
        if self._files.inspect(root / path) == "missing":
            return SetupItem.missing(path, "O arquivo não existe.", CreateFile(content=original))
        return self._compare(path, original, self._files.read(root / path))

    def _compare(self, path: str, original: bytes, content: bytes) -> SetupItem:
        try:
            found = decode_text(content)
        except UnreadableTextError as exc:
            return SetupItem.conflict(path, SetupRule.BUNDLE_FILE_DIFFERS, str(exc))
        difference = find_first_difference(decode_text(original).text, found.text)
        if difference is not None:
            return SetupItem.differs(path, SetupRule.BUNDLE_FILE_DIFFERS, difference)
        if found.encoding == "utf-8":
            return SetupItem.ok(path)
        reason = f"Regravado em UTF-8; estava em {found.encoding}."
        return SetupItem.missing(path, reason, UpdateFile(content=original, reason=reason))
```

**`architecture.md`.** O conteúdo é da pessoa: a regra só procura os dois links e acrescenta a seção padrão se faltar algum. Se o arquivo é diferente do modelo, o item sai marcado, com ou sem acréscimo, e é isso que gera o `next_action`. Arquivo recém-criado é igual ao modelo e não sai marcado.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/architecture_doc.py
class ArchitectureDocCheck:
    def __call__(self, root: Path) -> SetupItem:
        path = ARCHITECTURE_DOC
        conflict = self._check_path(root, path, expected="file")
        if conflict is not None:
            return conflict
        model = self._bundle.read_file("architecture_skeleton.md")
        if self._files.inspect(root / path) == "missing":
            return SetupItem.missing(path, "O arquivo não existe.", CreateFile(content=model))
        try:
            found = decode_text(self._files.read(root / path))
        except UnreadableTextError as exc:
            return SetupItem.conflict(path, SetupRule.UNREADABLE_TEXT, str(exc))
        if find_first_difference(decode_text(model).text, found.text) is None:
            return SetupItem.ok(path)
        item = SetupItem.ok(path)
        if not all(link in found.text for link in STANDARD_LINKS):
            reason = "Seção com os links do padrão acrescentada."
            content = append_block(found, STANDARD_SECTION)
            item = SetupItem.missing(path, reason, UpdateFile(content=content, reason=reason))
        return item.model_copy(update={"differs_from_model": True})
```

**`specs/`.** Só cria o `.gitkeep` se a pasta não existe ou está vazia.

```python
# src/py_sdd_toolkit/domain/project_setup/check_setup/service.py
class CheckSetup:
    def _check_specs_folder(self, root: Path) -> SetupItem:
        conflict = self._check_path(root, "specs", expected="directory")
        if conflict is not None:
            return conflict
        exists = self._files.inspect(root / "specs") == "directory"
        if exists and not self._files.is_empty(root / "specs"):
            return SetupItem.ok("specs")
        return SetupItem.missing("specs/.gitkeep", "Falta.", CreateFile(content=b""))
```

Para detalhar: `SetupItem.differs()`, a troca do começo do caminho (`skills/` por `.agents/skills/` etc.) e o bundle e o projeto falsos dos testes.

## 5. Critérios de conclusão
- [ ] Arquivo do bundle: falta, igual, diferente e outro encoding dão a situação e a mudança descritas, nos três destinos de 4.2.
- [ ] `bundle_file_differs` traz número e texto da primeira linha diferente dos dois lados, inclusive quando um deles acabou.
- [ ] Arquivo a mais em uma pasta `sdd-*` não aparece no resultado.
- [ ] Caminho inesperado e caminho fora do projeto dão a regra de cada um, também para `specs/` e `architecture.md`.
- [ ] `architecture.md`: falta, igual ao modelo, com os dois links, sem um deles e ilegível dão o resultado de 4.2. No acréscimo, os bytes que já existiam são iguais.
- [ ] Projeto que não existe conta como pasta vazia, e vários conflitos saem juntos.
- [ ] A operação não tem como escrever: nenhum dos dois `Protocol` oferece isso.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
Se uma pasta inteira está errada, como `.agents` sendo um arquivo, cada arquivo que iria nela vira um conflito, e a lista fica longa. Segue a `SPEC.md` ("um por item").
