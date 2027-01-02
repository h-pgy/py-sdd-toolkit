---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 05: Escrita em disco

## 1. Objetivo
Criar `utils/files.py`, com as quatro funções da seção 4.6 da [SPEC.md](../../SPEC.md). Nenhuma deixa arquivo pela metade nem sobrescreve o que já existe. Não conhecem SDD nem `undo`: a `00_06` usa as mesmas.

Unidade: um módulo de `utils/`.

## 2. Código relacionado
Nenhum: `src/py_sdd_toolkit/utils/` não existe. Não confunda com `src/py_sdd_toolkit/cli/utils/`, que é da CLI.

## 3. Arquivos
```text
src/py_sdd_toolkit/utils/
├── __init__.py            # [C] vazio, se a pasta ainda não existir
└── files.py               # [C] as quatro funções
tests/utils/test_files.py  # [C]
```

## 4. Snippets

**Arquivo temporário ao lado.** É o que garante que nada fica pela metade: o conteúdo vai inteiro para outro nome, na mesma pasta, e só depois ganha o nome final, em uma operação única do sistema. `fsync` cobre queda de energia. Em qualquer erro, o temporário some. Com o processo morto à força, pode sobrar só um `.nome.xxxx.tmp`.

```python
# src/py_sdd_toolkit/utils/files.py
@contextmanager
def _temporary_beside(path: Path, content: bytes) -> Iterator[Path]:
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(4)}.tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        yield temporary
    finally:
        temporary.unlink(missing_ok=True)
```

**Arquivo: criar e trocar.** `create_file` usa `os.link` porque ele falha se o nome já existe; `os.replace` sobrescreveria sem avisar. `replace_file` resolve o symlink antes, para trocar o arquivo de destino e manter o symlink, e copia a permissão. Os dois levantam o erro do sistema: `FileExistsError` no primeiro, `FileNotFoundError` no segundo.

```python
# src/py_sdd_toolkit/utils/files.py
def create_file(path: Path, content: bytes) -> None:
    with _temporary_beside(path, content) as temporary:
        os.link(temporary, path)  # falha se path já existe; rename sobrescreveria


def replace_file(path: Path, content: bytes) -> None:
    target = path.resolve(strict=True)
    with _temporary_beside(target, content) as temporary:
        temporary.chmod(stat.S_IMODE(target.stat().st_mode))
        os.replace(temporary, target)
```

**Symlink.** Destino absoluto é erro de programação: quebraria ao mover o projeto. O sistema já recusa nome existente. `target_is_directory` só importa no Windows.

```python
# src/py_sdd_toolkit/utils/files.py
def create_symlink(path: Path, target: Path) -> None:
    if target.is_absolute():
        raise ValueError(f"O destino do symlink precisa ser relativo: {target}")
    path.symlink_to(target, target_is_directory=(path.parent / target).is_dir())
```

Para detalhar: `create_directory()`, que é só `path.mkdir()`.

## 5. Critérios de conclusão
- [ ] `create_directory` cria uma pasta só; falha se ela já existe ou se falta a de cima.
- [ ] `create_file` grava os bytes exatos, com a permissão padrão do usuário. Se o nome já existe, inclusive como symlink quebrado, falha e não muda nada.
- [ ] `replace_file` mantém a permissão e, em symlink, troca o destino e mantém o symlink.
- [ ] Com falha na escrita ou na troca, o original continua inteiro e não sobra temporário.
- [ ] `create_symlink` recusa destino absoluto e nome que já existe.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
`os.link` não funciona em alguns sistemas de arquivos, como exFAT. Lá a ação falha e desfaz tudo, com o erro do sistema. A alternativa seria conferir e depois renomear, com uma brecha em que outro processo poderia criar o arquivo no meio. Preferi a garantia da `SPEC.md`.
