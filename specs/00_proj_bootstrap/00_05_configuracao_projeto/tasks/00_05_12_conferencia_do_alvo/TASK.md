---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 12: Conferência do alvo

## 1. Objetivo
Criar `domain/project_setup/check_target/`, que diz se a pasta alvo serve, com a regra e a mensagem de cada bloqueio da seção 4.1 da [SPEC.md](../../SPEC.md). A `00_06` e a `00_07` usam a mesma operação.

Unidade: uma operação de domínio.

## 2. Código relacionado
- `src/py_sdd_toolkit/integrations/project_files/` e `git/` (tasks 10 e 11): atendem os dois `Protocol`. Não são importados aqui; os testes usam versões falsas em memória.

## 3. Arquivos
```text
src/py_sdd_toolkit/domain/
├── __init__.py                # [C] vazio, se a pasta ainda não existir
└── project_setup/
    ├── __init__.py            # [C] vazio, idem
    └── check_target/
        ├── __init__.py        # [C] fachada: CheckTarget e os DTOs
        ├── dtos.py            # [C]
        ├── protocols.py       # [C] TargetReader e GitReader
        ├── constants.py       # [C] as mensagens de 4.1
        └── service.py         # [C]
tests/domain/project_setup/check_target/test_check_target.py   # [C]
```

## 4. Snippets

**Contrato.** O problema volta no resultado, e não como exceção: o domínio não conhece `ApplicationError`, e quem escolhe o código de erro é o caso de uso.

```python
# src/py_sdd_toolkit/domain/project_setup/check_target/dtos.py
class TargetRule(StrEnum): ...   # as cinco regras de 4.1, como path_is_home

class TargetProblem(BaseModel):   # frozen
    rule: TargetRule
    message: str
    detail: str                   # em not_a_git_repository, a resposta do Git

class CheckTargetInput(BaseModel):   # frozen
    path: Path                    # absoluto

class CheckTargetOutput(BaseModel):   # frozen
    project_root: Path            # absoluto, sem symlink
    exists: bool                  # False: só a última pasta falta, e a ação a cria
    problem: TargetProblem | None = None
```

```python
# src/py_sdd_toolkit/domain/project_setup/check_target/protocols.py
class TargetReader(Protocol):
    def resolve(self, path: Path) -> Path: ...
    def is_home(self, path: Path) -> bool: ...
    def inspect(self, path: Path) -> PathKind: ...


class GitReader(Protocol):
    def is_installed(self) -> bool: ...
    def find_problem(self, folder: Path) -> str | None: ...
```

**Roteiro.** O caminho é conferido antes do Git: não adianta mandar rodar `git init` em uma pasta que não serve. O tipo é lido antes de seguir os symlinks, senão um symlink quebrado pareceria uma pasta a criar.

```python
# src/py_sdd_toolkit/domain/project_setup/check_target/service.py
class CheckTarget:
    """Diz se a pasta alvo serve: caminho, pasta pessoal e repositório Git."""

    def __call__(self, input_dto: CheckTargetInput) -> CheckTargetOutput:
        kind = self._paths.inspect(input_dto.path)  # antes do resolve: acha symlink quebrado
        root = self._paths.resolve(input_dto.path)
        exists = kind == "directory"
        problem = self._find_path_problem(root, kind) or self._find_git_problem(root, exists)
        return CheckTargetOutput(project_root=root, exists=exists, problem=problem)

    def _find_path_problem(self, root: Path, kind: str) -> TargetProblem | None:
        if self._paths.is_home(root):
            return _problem(TargetRule.PATH_IS_HOME, _HOME, root)
        if kind == "directory":
            return None
        if kind == "missing":
            return self._find_parent_problem(root)
        return _problem(TargetRule.PATH_NOT_DIRECTORY, _NOT_DIRECTORY, root)

    def _find_parent_problem(self, root: Path) -> TargetProblem | None:
        """Só a última pasta pode faltar: mais do que isso parece erro de digitação."""
        parent = root.parent
        if self._paths.inspect(parent) == "directory":
            return None
        return _problem(TargetRule.PATH_PARENT_MISSING, _PARENT_MISSING, root, parent=parent)

    def _find_git_problem(self, root: Path, exists: bool) -> TargetProblem | None:
        if not self._git.is_installed():
            return _problem(TargetRule.GIT_NOT_INSTALLED, _NO_GIT, root)
        answer = self._git.find_problem(root if exists else root.parent)
        if answer is None:
            return None
        message = _NOT_REPOSITORY if exists else _NOT_REPOSITORY_MISSING
        return _problem(TargetRule.NOT_A_GIT_REPOSITORY, message, root, detail=answer)
```

A pasta pessoal vem primeiro porque é a única que existe, é pasta e pode até ser um repositório, mas nunca pode ser alterada. Se a pasta ainda não existe, vale o repositório da pasta de cima.

Para detalhar: `_problem()`, que preenche a mensagem, e o texto das mensagens.

## 5. Critérios de conclusão
- [ ] Cada linha da tabela de bloqueio de 4.1 dá a `rule` e a mensagem dela, com o caminho.
- [ ] A pasta pessoal bloqueia mesmo que seja um repositório Git.
- [ ] Arquivo no lugar da pasta, ou no da pasta de cima, e symlink quebrado dão `path_not_directory`.
- [ ] Se só a última pasta falta, `exists` é falso, o Git é consultado na de cima e, fora de repositório, a mensagem manda criar a pasta antes do `git init`.
- [ ] Sem Git instalado, a resposta é `git_not_installed`, e o repositório não é consultado.
- [ ] Com problema no caminho, o Git não é consultado.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
