---
status: approved
task_type: task
spec_version: 1
depends_on:
  - 00_04_01_documentos_do_projeto
allowed_existing_files:
  - tests/conftest.py
  - tests/test_main.py
---

# Task 02: Testes de ponta a ponta

## 1. Objetivo
Proteger o que a CLI já faz antes de mexer em `src/`, entrando por `main` e `main_agent`. A unidade é do tipo 6, porque a task só tem testes.

O comportamento já existe, então os testes passam de primeira. A prova de que cada um detecta o erro é quebrar o código por um instante, ver a falha e desfazer (`testing_standard.md`, seção 4).

## 2. Código relacionado
- `src/py_sdd_toolkit/main.py:10`: os dois entrypoints.
- `src/py_sdd_toolkit/cli/runner/factory.py:27`: chama `SharedContextFactory.create`, que a fixture substitui.
- `tests/test_main.py:93`: já substitui o mesmo ponto para simular falha na inicialização.

## 3. Arquivos
```text
tests/
├── conftest.py    # [A] hoje vazio; recebe a ação de teste e a fixture run_cli
└── test_main.py   # [A] ganha os testes novos; os 5 atuais não mudam
```

## 4. Snippets

**Fixture `run_cli`.** Registra a ação `demo`, troca os três streams e chama o entrypoint. O resultado que a ação terá vem em `outcome`, para existir uma ação só. As asserções dos testes usam apenas `CliRun`, por isso sobrevivem às próximas tasks.

```python
Outcome = Literal["ok", "blocked", "corrupted", "crash"]

@dataclass(frozen=True)
class CliRun:
    exit_code: int
    stdout: str
    stderr: str

class RunCli(Protocol):
    def __call__(
        self, entrypoint: Callable[[Sequence[str]], int], argv: Sequence[str],
        *, outcome: Outcome = "ok", stdin: str = "",
    ) -> CliRun: ...

@pytest.fixture
def run_cli(monkeypatch: pytest.MonkeyPatch) -> RunCli:
    def _run(entrypoint, argv, *, outcome="ok", stdin=""):
        stdout, stderr = io.StringIO(), io.StringIO()
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
        monkeypatch.setattr(sys, "stdout", stdout)
        monkeypatch.setattr(sys, "stderr", stderr)
        monkeypatch.setattr(
            SharedContextFactory, "create", staticmethod(lambda: _demo_context(outcome))
        )
        return CliRun(entrypoint(argv), stdout.getvalue(), stderr.getvalue())
    return _run
```

**Ação `demo`.** Exige um estado próprio, para o envelope mostrar um estado que não é o padrão. O estado corrompido vem do validador, como virá na vida real, e os outros erros vêm de `_execute`.

```python
class DemoInput(BaseModel):
    name: str = "padrao"   # sem binding próprio, `sdd demo` sempre envia {}

class _DemoUseCase(BaseUseCase[DemoInput, dict[str, str]]):
    required_states = (_DemoState,)

    def _execute(self, input_dto: DemoInput) -> dict[str, str]:
        if self._outcome == "blocked":
            raise BlockedActionError(code=ErrorCode.GATE_PRECONDITION_FAILED, message="bloqueado")
        if self._outcome == "crash":
            raise RuntimeError("falha inesperada")
        return {"name": input_dto.name}

class _DemoStateValidator:   # fase 1 levanta CorruptedStateError com outcome="corrupted"
    ...
```

Para detalhar: `_demo_context()`, o descritor da ação e os dois métodos de `_DemoStateValidator`.

## 5. Critérios de conclusão
- [ ] Sucesso: `sdd demo` escreve texto em `stdout`; `sdd demo --json` e `sdd_agent demo --input` escrevem o envelope completo, com exit code `0`.
- [ ] Entrada do `sdd_agent`: o pipe chega ao caso de uso; `--input` vence o pipe; sem nenhum dos dois, vale `{}`.
- [ ] `schema demo` e `demo --schema` devolvem a mesma resposta.
- [ ] Bloqueio (`1`) e estado corrompido (`2`): texto em `stderr`; JSON em `stdout`, com `stderr` vazio.
- [ ] Exceção inesperada no caso de uso: exit code `3`, `INTERNAL_ERROR`, `command` igual a `demo`, um único JSON em `stdout` e traceback em `stderr`. Em texto, `stdout` vazio, com traceback e erro em `stderr`; o teste não compara o `stderr` inteiro, porque a linha de log do logger próprio sai na spec.
- [ ] JSON inválido em `--input`: `INVALID_ARGUMENT` e exit code `1`.
- [ ] Os testes não verificam o que a seção 4.2 da `SPEC.md` muda. Na exceção inesperada, ficam fora `context`, `state` e avisos.
- [ ] Cada teste novo falhou com o código quebrado de propósito, e `git diff -- src` termina vazio.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
