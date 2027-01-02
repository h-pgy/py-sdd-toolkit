---
status: draft
task_type: task
spec_version: 1
depends_on:
  - 00_05_06_ctrl_c_na_base
  - 00_05_19_comando_no_terminal
allowed_existing_files:
  - tests/conftest.py
---

# Task 20: Prova de ponta a ponta

## 1. Objetivo
Provar a ação inteira, pelos entrypoints e com disco, Git e bundle de verdade: em projeto vazio, em cópia deste repositório, a partir do wheel e com falha em cada passo (critérios 1, 2, 19, 25, 26 e 27 da [SPEC.md](../../SPEC.md)).

Unidade do tipo 6: só testes. Eles devem passar de primeira: marque-os assim no `TESTS.md` e prove que detectam o erro. Se algum falhar por defeito do código, pare e proponha um `bugfix`.

## 2. Código relacionado
- `tests/conftest.py` (task 04): as fixtures dos wheels.
- `src/py_sdd_toolkit/application/commands/configure_project.py` (task 17): onde a falha é provocada.
- [IDEACAO.md](../../IDEACAO.md), seção 3.10: o passo a passo do teste principal.
- `guidelines/project/testing.md`, seções 1, 2 e 4: a ação real não usa `run_cli`.

## 3. Arquivos
```text
tests/
├── conftest.py                          # [A] fixtures: fotografia, projeto com git init e cópia do repositório
├── test_configure_project.py            # [C] projeto vazio e segunda execução
├── test_configure_project_here.py       # [C] cópia deste repositório, em desenvolvimento e pelo wheel
└── test_configure_project_rollback.py   # [C] falha em cada passo
```
`tests/conftest.py` está travado na `00_04` e, desde a task 04, também nesta spec: regrave o hash nas duas.

## 4. Snippets

**Fotografia.** É o que prova que nada mudou, e não usa a conferência de propósito: se ela tivesse um defeito, não poderia aprovar a si mesma. Guarda conteúdo, destino de symlink e permissão. `.git/` fica de fora.

```python
# tests/conftest.py
def take_snapshot(root: Path) -> dict[str, tuple[str, bytes | str | None, int]]:
    snapshot: dict[str, tuple[str, bytes | str | None, int]] = {}
    for path in root.rglob("*"):
        name = path.relative_to(root)
        if name.parts[0] == ".git":
            continue
        mode = stat.S_IMODE(path.lstat().st_mode)
        if path.is_symlink():
            snapshot[str(name)] = ("symlink", os.readlink(path), mode)
        elif path.is_dir():
            snapshot[str(name)] = ("pasta", None, mode)
        else:
            snapshot[str(name)] = ("arquivo", path.read_bytes(), mode)
    return snapshot
```

**Falha em cada passo.** Troca as quatro funções de escrita por versões que contam as chamadas e falham na de número `fail_at`. O teste roda a ação com `fail_at` em 1, 2, 3 e assim por diante, até uma execução terminar sem falha. Assim todo passo é coberto, mesmo que a lista de arquivos mude. O alvo já tem arquivos da pessoa, com `CRLF` e permissão diferente da padrão.

```python
# tests/test_configure_project_rollback.py
WRITERS = ("create_directory", "create_file", "replace_file", "create_symlink")


class _FailingWriter:
    """Falha na escrita de número `fail_at`, por erro de disco ou por Ctrl+C."""

    def __init__(self, *, fail_at: int, interrupt: bool) -> None:
        self._fail_at = fail_at
        self._interrupt = interrupt
        self._calls = 0

    def wrap(self, write: Callable[..., None]) -> Callable[..., None]:
        def _write(*args: Any) -> None:
            self._calls += 1
            if self._calls == self._fail_at:
                if not self._interrupt:
                    raise OSError("disco cheio")
                signal.raise_signal(signal.SIGINT)   # o command termina; depois tudo é desfeito
            write(*args)

        return _write
```

No protótipo, com um bundle reduzido, foram 23 passos por tipo de falha, e a pasta voltou igual em todos.

**Pelo wheel.** Roda outro processo, com o wheel aberto no `PYTHONPATH`, que vem antes da instalação editável. O teste confere também de onde o pacote foi importado: sem isso, ele poderia usar o código do repositório e passar sem provar nada.

Para detalhar: a fixture que copia o repositório (sem `.git`, `.venv` e caches, com `symlinks=True`) e roda `git init` na cópia, e a chamada do processo do wheel.

## 5. Critérios de conclusão
- [ ] Em projeto vazio, com e sem `--claude`, a ação cria os itens de 4.2 da `SPEC.md`, e a conferência em seguida só traz `ok`.
- [ ] A segunda execução tem `created` e `changed` vazios, e a fotografia é igual.
- [ ] Na cópia deste repositório, a ação termina com sucesso, sem `warning`, com as duas listas vazias e a fotografia igual. O `next_action` sugere a revisão do `architecture.md`.
- [ ] O mesmo vale com o código e os originais vindos do wheel.
- [ ] Com um arquivo do bundle alterado na cópia, a ação bloqueia com `FILE_CONFLICT`.
- [ ] Com falha em cada passo, por erro de escrita e por Ctrl+C, a fotografia é igual à de antes.
- [ ] Nenhum teste lê ou escreve na pasta pessoal de verdade: `HOME` é trocado.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
O critério 28 da `SPEC.md`, rodar a ação no repositório de verdade, exige `git status` limpo e fica para o `sdd-review`, depois do commit desta task.
