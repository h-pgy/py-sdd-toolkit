---
status: done
task_type: refactor
spec_version: 1
depends_on:
  - 00_04_02_testes_ponta_a_ponta
allowed_existing_files:
  - src/py_sdd_toolkit/**
  - tests/**
---

# Task 03: Mover `app/` para `application/`

## 1. Objetivo
Trocar o nome da camada em pastas, imports e textos, e levar os marcadores `# sdd-task:` que já existem para o topo dos arquivos. Contrato e comportamento não mudam. As fachadas continuam cheias: esvaziá-las tira testes, e isso fica para as tasks 08 e 10.

**Exceção à regra dos marcadores:** nenhum arquivo ganha o marcador desta task. Ela só troca nomes, e marcar quase todo o `src/` esconderia de onde veio cada código.

A lista de arquivos usa `**` porque a troca alcança quase todos. O que pode mudar neles está limitado à seção 4.

## 2. Código relacionado
- `src/py_sdd_toolkit/app/state/ports.py:10`: `StateValidatorPort`, o único `ports.py` de `app/` que continua, agora em `protocols.py`.
- `tests/app/state/test_base.py:73` e `test_state_validator_port.py:215`: procuram o nome do pacote e o do arquivo em texto.
- `src/py_sdd_toolkit/app/enums.py:6` e `cli/router/executor.py:44`: marcadores com `# noqa: E501` no fim, que uma busca simples não acha.

## 3. Arquivos
```text
src/py_sdd_toolkit/
├── [M] app/ -> application/
├── [M] application/state/ports.py -> application/state/protocols.py
└── cli/, main.py                        # [A] imports e marcadores
tests/
├── [M] app/ -> application/
└── application/, cli/, conftest.py, test_main.py   # [A] imports e nomes em texto
```

## 4. Passos
Ensaiados em uma cópia do repositório no commit `65d2f58`, já com a task 02: os 164 testes passaram, com a mesma coleta, e `ruff` e `mypy` ficaram limpos.

1. Guarde a coleta: `uv run pytest --collect-only -q -o addopts= > /tmp/antes.txt`. O `pyproject.toml` já passa `-q`; sem o `-o addopts=`, a saída traz só a contagem por arquivo, não os nomes.
2. Apague os `__pycache__` de `src/` e `tests/`, que guardam o nome antigo, e mova as duas pastas e o `ports.py` com `mv`. O Git reconhece a mudança de lugar da maioria; dez arquivos pequenos de `src/`, quase só imports, aparecem no commit como apagado e novo.
3. Troque `py_sdd_toolkit.app` por `py_sdd_toolkit.application` em `src/` e `tests/`, com limite de palavra (`\b`), e `application.state.ports` por `application.state.protocols`. Em `test_state_validator_port.py`, troque também `"ports.py"`.
4. Troque "app" nas seis docstrings que citam a camada: `context.py`, `base/__init__.py`, `base/use_case/__init__.py`, `base/use_case/base.py` (duas) e `results/status.py`.
5. Rode o script dos marcadores.
6. Rode `uv run ruff check --fix .`: o nome maior estoura a linha em três imports, que passam a quebrar.
7. Regrave em `tests.sha256` os hashes de `tests/conftest.py` e `tests/test_main.py`, os únicos travados.

## 5. Testes que mudam
Só caminho, imports e nomes em texto, em todos os arquivos de `tests/app/` e `tests/cli/` (menos `cli/router/streams/test_streams.py`, que não cita a camada), em `tests/conftest.py` e em `tests/test_main.py`. Os caminhos antigos de spec usados como dado de teste (`specs/proj_bootstrap/...`) ficam.

## 6. Snippets

**Marcadores.** Junta os marcadores que cada arquivo já tem, tira as repetições, corrige o caminho e escreve tudo no topo. Arquivo sem marcador não é tocado. É um script descartável, que não entra no repositório.

```python
MARKER = re.compile(r"^\s*# sdd-task: (\S+)(?:\s+# noqa: E501)?\s*$")
OLD = re.compile(r"specs/proj_bootstrap/01_contratos_cli/tasks/(\w+)/TASK\.md")
NEW = r"specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_\1/TASK.md"

for path in sorted(Path("src").rglob("*.py")):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    found = [match[1] for line in lines if (match := MARKER.match(line))]
    if not found:
        continue
    tasks = dict.fromkeys(OLD.sub(NEW, task) for task in found)
    body = "".join(line for line in lines if not MARKER.match(line)).lstrip("\n")
    header = "".join(f"# sdd-task: {task}\n" for task in tasks)
    path.write_text(header + body, encoding="utf-8")
```

## 7. Critérios de conclusão
- [x] `src/py_sdd_toolkit/app/` e `tests/app/` não existem, e `grep -rnE --include="*.py" "py_sdd_toolkit\.app\b" src tests` sai vazio.
- [x] `grep -rnE --include="*.py" "camada app\b|\bapp\.(base|results)" src` sai vazio.
- [x] A coleta de testes é igual à de antes, nome a nome, trocando `tests/app` por `tests/application`.
- [x] `grep -rn "sdd-task: specs/proj_bootstrap" src` sai vazio, e todo caminho citado em marcador existe.
- [x] Nenhum marcador fica fora do topo do arquivo nem se repete nele, e nenhum cita esta task.
- [x] O diff, sem marcadores, só tem caminho, import, quebra de linha e nome em texto.
- [x] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `sha256sum -c` do `tests.sha256` também.
