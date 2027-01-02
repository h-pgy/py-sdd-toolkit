---
status: draft
task_type: task
spec_version: 1
depends_on: []
allowed_existing_files: []
---

# Task 11: Consulta ao Git

## 1. Objetivo
Criar `integrations/git/`, que pergunta ao comando `git` se uma pasta está em um repositório. Só leitura: nunca roda `git init`.

Unidade: uma integração.

## 2. Código relacionado
Nenhum. Quem consome é a task 12, pelo `GitReader`.

## 3. Arquivos
```text
src/py_sdd_toolkit/integrations/
├── __init__.py            # [C] vazio, se a pasta ainda não existir
└── git/
    ├── __init__.py        # [C] fachada: GitClient
    └── client.py          # [C]
tests/integrations/git/test_git.py   # [C] em tmp_path, com git init
```

## 4. Snippets

**A pergunta.** Em vez de procurar a pasta `.git`, pergunta ao próprio Git, que também recusa repositório de outro dono e repositório sem pasta de trabalho. Devolve a resposta dele, e não só "sim" ou "não", porque ela vai para o `detail` do erro. `GIT_DIR` e `GIT_WORK_TREE` saem do ambiente: dentro de um hook do Git, fariam qualquer pasta parecer um repositório.

```python
# src/py_sdd_toolkit/integrations/git/client.py
class GitClient:
    """Diz se uma pasta está em um repositório."""

    def is_installed(self) -> bool:
        return shutil.which("git") is not None

    def find_problem(self, folder: Path) -> str | None:
        """A resposta do Git quando ele não reconhece a pasta; `None` se está tudo certo."""
        answer = subprocess.run(
            ["git", "-C", str(folder), "rev-parse", "--show-toplevel"],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            env=self._clean_environment(),
            text=True,
            errors="replace",
            check=False,
        )
        return None if answer.returncode == 0 else answer.stderr.strip()

    def _clean_environment(self) -> dict[str, str]:
        """Dentro de um hook do Git, essas variáveis apontariam para outro repositório."""
        ignored = {"GIT_DIR", "GIT_WORK_TREE"}
        return {name: value for name, value in os.environ.items() if name not in ignored}
```

Para detalhar: nada.

## 5. Critérios de conclusão
- [ ] Na raiz e em subpasta de um repositório, `find_problem` devolve `None`.
- [ ] Fora de repositório, devolve a mensagem do Git. O teste usa `GIT_CEILING_DIRECTORIES` para não depender de onde fica o `tmp_path`.
- [ ] `GIT_DIR` apontando para outro repositório não muda a resposta.
- [ ] `is_installed` é falso com `PATH` vazio.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
