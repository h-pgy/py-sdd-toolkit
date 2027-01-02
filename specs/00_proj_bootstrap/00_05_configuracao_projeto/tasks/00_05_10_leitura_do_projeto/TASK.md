---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 10: Leitura do projeto

## 1. Objetivo
Criar `integrations/project_files/`, que responde às perguntas das duas conferências sobre o disco: o que há em um caminho, para onde ele leva e quais são os bytes. Nunca escreve.

Unidade: uma integração.

## 2. Código relacionado
Nenhum. Quem consome são as tasks 12 (`TargetReader`) e 13 (`ProjectReader`), e cada uma declara só os métodos que usa.

## 3. Arquivos
```text
src/py_sdd_toolkit/integrations/
├── __init__.py            # [C] vazio, se a pasta ainda não existir
└── project_files/
    ├── __init__.py        # [C] fachada: ProjectFilesClient
    └── client.py          # [C]
tests/integrations/project_files/test_project_files.py   # [C] em tmp_path
```

## 4. Snippets

**O que há no caminho.** Percorre da raiz até o fim porque o problema pode estar no meio: `.claude` pode ser um arquivo, e `.agents`, um symlink quebrado. Se só olhasse o fim, os dois pareceriam "não existe", e a ação falharia ao escrever. `PathKind` é um `Literal`, e não um enum, para o domínio declarar o mesmo tipo sem importar a integração.

```python
# src/py_sdd_toolkit/integrations/project_files/client.py
PathKind = Literal["missing", "file", "directory", "unusable"]
```

```python
# src/py_sdd_toolkit/integrations/project_files/client.py
class ProjectFilesClient:
    """Lê caminhos do projeto alvo; nunca escreve."""

    def inspect(self, path: Path) -> PathKind:
        """`unusable`: symlink quebrado, arquivo no meio do caminho ou arquivo especial."""
        for step in (*reversed(path.parents), path):
            if not step.exists():
                return "unusable" if step.is_symlink() else "missing"
            if step != path and not step.is_dir():
                return "unusable"
        if path.is_dir():
            return "directory"
        return "file" if path.is_file() else "unusable"
```

**Para onde o caminho leva.** As comparações são feitas depois de seguir os symlinks, e valem também para caminho que ainda não existe. `is_home` segue os dois lados, porque a pasta pessoal pode ser alcançada por um symlink. Sem pasta pessoal conhecida, como em alguns containers, nenhum caminho é ela.

```python
# src/py_sdd_toolkit/integrations/project_files/client.py
class ProjectFilesClient:
    """Lê caminhos do projeto alvo; nunca escreve."""

    def is_home(self, path: Path) -> bool:
        try:
            return path.resolve() == Path.home().resolve()
        except RuntimeError:  # o sistema não informa a pasta pessoal
            return False

    def is_inside(self, path: Path, root: Path) -> bool:
        return path.resolve().is_relative_to(root.resolve())

    def same_place(self, first: Path, second: Path) -> bool:
        return first.resolve() == second.resolve()
```

Para detalhar: `resolve()`, `is_symlink()`, `is_empty()` e `read()`, que só repassam a `pathlib`. Estão aqui porque o domínio não acessa o disco.

## 5. Critérios de conclusão
- [ ] `inspect` distingue: não existe, arquivo, pasta, e `unusable` para symlink quebrado, symlink em círculo e arquivo no meio do caminho.
- [ ] Symlink para arquivo ou pasta que existe conta como o destino.
- [ ] `is_home` reconhece a pasta pessoal direto e por symlink, com `HOME` trocado no teste.
- [ ] `is_inside` recusa caminho que sai do projeto por um symlink, mesmo que o fim não exista.
- [ ] `same_place` funciona nas duas direções do symlink.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
