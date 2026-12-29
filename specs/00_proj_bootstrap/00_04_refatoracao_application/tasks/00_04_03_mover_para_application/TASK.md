---
status: draft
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
Trocar o nome da camada em pastas, imports e textos, e pôr os marcadores `# sdd-task:` no topo dos arquivos. Contrato e comportamento não mudam. As fachadas continuam cheias: esvaziá-las tira testes, e isso fica para as tasks 08 e 10.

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
Ensaiados em uma cópia do repositório no commit `280ddcf`, antes da task 02: os 146 testes passaram, com a mesma coleta, e `ruff` e `mypy` ficaram limpos.

1. Guarde a coleta: `uv run pytest --collect-only -q > /tmp/antes.txt`.
2. Mova as duas pastas e o `ports.py` com `mv`. O Git reconhece a mudança de lugar no commit.
3. Troque `py_sdd_toolkit.app` por `py_sdd_toolkit.application` em `src/` e `tests/`, com limite de palavra (`\b`), e `application.state.ports` por `application.state.protocols`. Em `test_state_validator_port.py`, troque também `"ports.py"`.
4. Troque "app" nas seis docstrings que citam a camada: `context.py`, `base/__init__.py`, `base/use_case/__init__.py`, `base/use_case/base.py` (duas) e `results/status.py`.
5. Rode o script dos marcadores.
6. Rode `uv run ruff check --fix .`: o nome maior estoura a linha em um import e muda a quebra de outros.

## 5. Testes que mudam
Só caminho, imports e nomes em texto, em todos os arquivos de `tests/app/` e `tests/cli/`, em `tests/conftest.py` e em `tests/test_main.py`. Os caminhos antigos de spec usados como dado de teste (`specs/proj_bootstrap/...`) ficam.

## 6. Snippets

**Marcadores.** Junta os marcadores de cada arquivo, tira as repetições, corrige o caminho e escreve tudo no topo. Arquivo sem marcador e sem import da camada não é tocado. É um script descartável, que não entra no repositório.

```python
MARKER = re.compile(r"^\s*# sdd-task: (\S+)(?:\s+# noqa: E501)?\s*$")
OLD = re.compile(r"specs/proj_bootstrap/01_contratos_cli/tasks/(\w+)/TASK\.md")
NEW = r"specs/00_proj_bootstrap/00_01_contratos_cli/tasks/00_01_\1/TASK.md"
THIS = (
    "specs/00_proj_bootstrap/00_04_refatoracao_application/"
    "tasks/00_04_03_mover_para_application/TASK.md"
)

for path in sorted(Path("src").rglob("*.py")):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    found = [match[1] for line in lines if (match := MARKER.match(line))]
    if not found and not any("py_sdd_toolkit.application" in line for line in lines):
        continue
    tasks = dict.fromkeys([*(OLD.sub(NEW, task) for task in found), THIS])
    body = "".join(line for line in lines if not MARKER.match(line)).lstrip("\n")
    header = "".join(f"# sdd-task: {task}\n" for task in tasks)
    path.write_text(header + body, encoding="utf-8")
```

## 7. Critérios de conclusão
- [ ] `src/py_sdd_toolkit/app/` e `tests/app/` não existem, e `grep -rnE "py_sdd_toolkit\.app\b" src tests` sai vazio.
- [ ] `grep -rnE "camada app\b|\bapp\.(base|results)" src` sai vazio.
- [ ] A coleta de testes é igual à de antes, trocando `tests/app` por `tests/application`.
- [ ] `grep -rn "sdd-task: specs/proj_bootstrap" src` sai vazio, e todo caminho citado em marcador existe.
- [ ] Nenhum marcador fica fora do topo do arquivo nem se repete nele.
- [ ] O diff, sem marcadores, só tem caminho, import, quebra de linha e nome em texto.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
