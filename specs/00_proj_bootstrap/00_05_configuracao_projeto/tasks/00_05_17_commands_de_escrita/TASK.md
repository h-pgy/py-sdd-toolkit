---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_05_escrita_em_disco
allowed_existing_files: []
---

# Task 17: Commands de escrita

## 1. Objetivo
Criar os quatro commands da seção 3 da [SPEC.md](../../SPEC.md), cada um com `undo`. São passos do `configure-project` e escrevem só por `utils/files`.

Unidade do tipo 6: o padrão não tem commands; eles são próprios deste projeto (`guidelines/project/architecture.md`, seção 4).

## 2. Código relacionado
- `src/py_sdd_toolkit/application/commands/base.py:12`: `BaseCommand`.
- `src/py_sdd_toolkit/utils/files.py` (task 05): as quatro funções.
- `guidelines/project/architecture.md`, seção 4, "Commands": o command que falha limpa o próprio rastro.

## 3. Arquivos
```text
src/py_sdd_toolkit/application/commands/
└── configure_project.py      # [C] os quatro commands, as entradas e _MissingParents
tests/application/commands/
└── test_configure_project.py # [C] em tmp_path
```
Ficam em um arquivo só porque são curtos e mudam juntos, com a ação.

## 4. Snippets

**Entradas.** Os caminhos são absolutos. A única exceção é o destino do symlink.

```python
# src/py_sdd_toolkit/application/commands/configure_project.py
@dataclass(frozen=True)
class FileContent:
    path: Path
    content: bytes


@dataclass(frozen=True)
class SymlinkTarget:
    path: Path
    target: Path  # relativo à pasta de `path`
```

**Pastas que faltam.** O `undo` só pode remover as pastas que o command criou. Por isso a lista é feita antes de criar e guardada pasta a pasta. `rmdir` recusa pasta com conteúdo: se outro programa pôs algo ali, a pasta fica, e o rollback avisa com `ROLLBACK_FAILED`.

```python
# src/py_sdd_toolkit/application/commands/configure_project.py
class _MissingParents:
    """As pastas acima de um caminho que só existem porque o command as criou."""

    def __init__(self, path: Path) -> None:
        self._missing = [parent for parent in path.parents if not parent.exists()]
        self._created: list[Path] = []

    def create(self) -> None:
        try:
            for folder in reversed(self._missing):
                create_directory(folder)
                self._created.append(folder)
        except BaseException:
            self.remove()
            raise

    def remove(self) -> None:
        while self._created:
            self._created.pop().rmdir()
```

**Pôr arquivo.** Se a escrita falhar, as pastas criadas saem antes de o erro subir: o command não chega a ser registrado, e ninguém mais as desfaria.

```python
# src/py_sdd_toolkit/application/commands/configure_project.py
class InstallSddFile(BaseCommand[FileContent, None]):
    """Põe no projeto um arquivo que falta, com as pastas dele."""

    def execute(self, input_dto: FileContent) -> None:
        self._parents = _MissingParents(input_dto.path)
        self._parents.create()
        try:
            create_file(input_dto.path, input_dto.content)
        except BaseException:
            self._parents.remove()
            raise
        self._path = input_dto.path

    def undo(self) -> None:
        self._path.unlink()
        self._parents.remove()
```

**Alterar arquivo.** Guarda os bytes, e não o texto, para o `undo` devolver o arquivo idêntico. A permissão e o symlink são mantidos por `replace_file`.

```python
# src/py_sdd_toolkit/application/commands/configure_project.py
class UpdateProjectFile(BaseCommand[FileContent, None]):
    """Troca o conteúdo de um arquivo que já existe."""

    def execute(self, input_dto: FileContent) -> None:
        original = input_dto.path.read_bytes()
        replace_file(input_dto.path, input_dto.content)
        self._before = FileContent(path=input_dto.path, content=original)

    def undo(self) -> None:
        replace_file(self._before.path, self._before.content)
```

Para detalhar: `CreateProjectDirectory`, que cria e remove uma pasta, e `LinkClaudeToAgents`, igual ao `InstallSddFile` com `create_symlink`.

## 5. Critérios de conclusão
- [ ] Cada command faz e desfaz o que a tabela da seção 3 da `SPEC.md` diz, e a pasta volta a ser igual à de antes.
- [ ] `InstallSddFile` e `LinkClaudeToAgents` criam as pastas que faltam; o `undo` remove só essas, e as que já existiam ficam, mesmo vazias.
- [ ] Com falha na escrita, não sobra arquivo, symlink nem pasta nova.
- [ ] `InstallSddFile` e `LinkClaudeToAgents` não sobrescrevem o que já existe.
- [ ] O `undo` de `UpdateProjectFile` devolve bytes e permissão. Em symlink, o destino volta e o symlink fica.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
