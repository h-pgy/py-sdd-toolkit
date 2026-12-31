---
status: draft
task_type: task
spec_version: 3
depends_on:
  - 00_04_08_composer_e_registro
  - 00_04_09_leitura_da_entrada
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/main.py
  - src/py_sdd_toolkit/cli/__init__.py
  - src/py_sdd_toolkit/cli/models.py
  - src/py_sdd_toolkit/cli/parser/stdin.py
  - src/py_sdd_toolkit/cli/router/**
  - src/py_sdd_toolkit/cli/runner/**
  - tests/conftest.py
  - tests/test_main.py
  - tests/cli/**
---

# Task 10: Roteiro único da CLI

## 1. Objetivo
Juntar os dois roteiros em um só, dentro do `CliRunner`, com a escolha entre `sdd` e `sdd_agent` à vista e um ponto de captura (decisão B da `IDEACAO.md`). `cli/router/` sai inteiro, a fachada `cli/__init__.py` fica vazia e o aviso de transição sai do `architecture.md`.

A unidade é a borda `cli/`. É a maior task da spec: dividi-la faria o roteiro antigo e o novo conviverem.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/router/dispatchers/human.py` e `agent.py`: os dois roteiros a juntar.
- `src/py_sdd_toolkit/cli/router/executor.py`: registro, validação da entrada e execução.
- `src/py_sdd_toolkit/cli/runner/factory.py`: `CliRunnerFactory`, que vira `build_cli_runner()`.
- `src/py_sdd_toolkit/cli/formatters/error.py`, `cli/parser/argv.py` e `cli/parser/stdin.py`: das tasks 04 e 09, usados como estão.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] sai o aviso de transição
src/py_sdd_toolkit/
├── main.py                # [A] build_cli_runner(modo).run(argv)
└── cli/
    ├── __init__.py        # [A] fica vazio
    ├── models.py          # [A] recebe CliIO, com os três streams obrigatórios
    ├── parser/stdin.py    # [A] StdinPort vira TextIO
    ├── router/            # [D] inteiro
    └── runner/
        ├── __init__.py    # [A] exporta CliRunner e build_cli_runner
        ├── factory.py     # [A] build_cli_runner() e os bindings do projeto
        ├── models.py      # [A] CliRequest no lugar de CliModeSpec
        ├── runner.py      # [A] o roteiro
        ├── error_handler.py, io_factories.py, ports.py   # [D] absorvidos pelo roteiro
tests/
├── conftest.py            # [A] só se a troca do contexto precisar
├── test_main.py           # [A] NullStdin vira StringIO; nenhuma asserção muda
└── cli/
    ├── test_models.py, formatters/, parser/, utils/   # [A] sai a verificação da fachada de cli/
    ├── router/                 # [D] ver a seção 4
    └── runner/test_runner.py   # [A] reescrito para o CliRunner novo
```

## 4. Testes que mudam
- `tests/cli/router/`: sai inteiro. O que era comportamento passa para `test_runner.py`:
  - bindings próprios de `parse_args` e `render` nos dois modos;
  - `render` próprio ignorado em `--json` e em erro;
  - próxima ação escrita no formato de cada modo;
  - `schema` de ação inexistente.
- `test_runner.py`: saem os testes de `CliModeSpec`, de `CliBootstrapErrorHandler`, dos protocolos, dos modos avulsos e do `__call__` que só repassa (`test_runner_protocols_and_thin_call_delegation`). Fica, reescrito, o do contexto sem `ActionRegistry`.
- Os testes de fachada de `cli/` perdem as linhas sobre `cli`. As das unidades continuam.

## 5. Snippets

**Pedido.** O que cada modo entrega ao passo comum. O payload é lido só depois de o comando ser conhecido e existir no registro, para o erro sair com o nome certo e ação inexistente não esperar `stdin`.

```python
@dataclass(frozen=True)
class CliRequest:
    command: str
    read_payload: Callable[[], str | Mapping[str, Any]]
    formatter: ResultFormatterProtocol
    wants_schema: bool = False
```

**Escolha do modo.** Os dois métodos dizem só o que é próprio de cada um: como ler e como responder em caso de erro.

```python
class CliRunner:
    def run(self, argv: Sequence[str] | None = None) -> int:
        args = sys.argv[1:] if argv is None else argv
        match self._mode:
            case CliMode.HUMAN:  # sdd
                return self._run_human(args)
            case CliMode.AGENT:  # sdd_agent
                return self._run_agent(args)

    def _run_human(self, argv: Sequence[str]) -> int:
        invocation = parse_human_argv(argv)
        json_formatter = JsonResultFormatter(mode=CliMode.HUMAN)
        return self._respond(
            lambda: self._read_human_request(invocation, json_formatter),
            unknown_command="cli",
            error_formatter=json_formatter if invocation.as_json else HumanResultFormatter(),
            error_stream=self._io.stdout if invocation.as_json else self._io.stderr,
        )
```

**Passo comum.** `command` avança junto com o que já se sabe, e por isso o erro sai com o nome da tabela 4.2 da `SPEC.md`. A escrita fica fora do `try`: se ela falhar, não há como responder. Ctrl+C não é `Exception` e passa direto.

```python
    def _respond(self, read_request, *, unknown_command, error_formatter, error_stream) -> int:
        command = "bootstrap"
        try:
            context = self._context_factory()
            registry = self._require_registry(context)
            command = unknown_command
            request = read_request()
            command = request.command
            result = self._execute(request, context, registry)
            text, stream = request.formatter(result), self._io.stdout
        except Exception as exc:
            if not isinstance(exc, ApplicationError):
                traceback.print_exception(exc, file=self._io.stderr)
            result = build_error_result(command, exc)
            text, stream = error_formatter(result), error_stream
        stream.write(f"{text}\n")
        return resolve_exit_code(result.status)
```

**Execução.** `schema` responde sem ler payload nem montar o caso de uso.

```python
    def _execute(self, request, context, registry) -> ExecutionResult[Any]:
        descriptor = registry.get(request.command)
        if request.wants_schema:
            return self._build_schema_result(request.command, registry)
        input_dto = ActionInputValidator()(descriptor, request.read_payload())
        return descriptor.run(context, input_dto)
```

**Montagem.** Só assinatura. Os streams são lidos de `sys` a cada chamada, e os bindings padrão são dois mapeamentos imutáveis, hoje vazios.

```python
def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = HUMAN_BINDINGS,
    agent_bindings: Mapping[str, CliAgentCommandBinding] = AGENT_BINDINGS,
) -> CliRunner: ...
```

Para detalhar: `_run_agent()`, `_read_human_request()`, `_read_agent_request()`, `_require_registry()` e `_build_schema_result()`.

## 6. Critérios de conclusão
- [ ] O `command` do erro segue a tabela 4.2 da `SPEC.md` nos dois modos: `bootstrap`, `cli` ou `agent`, e o comando chamado.
- [ ] Contexto sem `ActionRegistry` responde `bootstrap` e `INTERNAL_ERROR`.
- [ ] Bindings próprios valem nos dois modos. `render` próprio não é usado em `--json` nem em erro.
- [ ] Texto: sucesso em `stdout` e erro em `stderr`. JSON: tudo em `stdout`.
- [ ] Ação inexistente responde "Ação não registrada" sem ler `stdin`, mesmo com ele ilegível. Resolve o que a task 09 deixa pendente: até aqui, `stdin` é lido antes de consultar o registro, e o erro que sai é o da leitura.
- [ ] Exceção em `parse_args` ou em `render` de um binding responde com o comando chamado.
- [ ] `grep -rn "except " src/py_sdd_toolkit/cli` só acha o `CliRunner` e `parser/stdin.py`, que troca um erro por outro e não monta resposta.
- [ ] `cli/router/` e `tests/cli/router/` não existem, `cli/__init__.py` está vazio e `tests/` espelha `src/`.
- [ ] Nenhum nome da tabela 3.3 da `IDEACAO.md` que sai existe em `src/`.
- [ ] O aviso de transição saiu do `architecture.md`, e o documento bate com o código.
- [ ] Todo `# sdd-task:` de `src/` está no topo, sem repetição e com caminho que existe.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `pyproject.toml` e `uv.lock` não mudaram desde a `base_commit`.

## 7. A conferir
- Ação inexistente com `stdin` ilegível responde "Ação não registrada", porque o registro é consultado antes da leitura.
- O número de testes fica perto de 15. Se passar, `sdd-tdd` pede sua liberação.
