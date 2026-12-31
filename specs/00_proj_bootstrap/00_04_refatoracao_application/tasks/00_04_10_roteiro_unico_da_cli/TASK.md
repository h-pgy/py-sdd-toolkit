---
status: approved
task_type: task
spec_version: 5
depends_on:
  - 00_04_08_composer_e_registro
  - 00_04_09_leitura_da_entrada
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/main.py
  - src/py_sdd_toolkit/cli/__init__.py
  - src/py_sdd_toolkit/cli/models.py
  - src/py_sdd_toolkit/cli/formatters/__init__.py
  - src/py_sdd_toolkit/cli/formatters/models.py
  - src/py_sdd_toolkit/cli/parser/__init__.py
  - src/py_sdd_toolkit/cli/parser/models.py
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

Os dois `Protocol` que estão em `models.py` também se resolvem aqui:
- `CliCommandBindingProtocol` sai. Ele só existe para o `CliActionExecutor` atender os dois modos, e o roteiro novo recebe `CliHumanCommandBinding` e `CliAgentCommandBinding` direto.
- `ResultFormatterProtocol` fica, porque tem duas implementações, e vai para `formatters/protocols.py`, o lugar do padrão.

A unidade é a borda `cli/`. É a maior task da spec: dividi-la faria o roteiro antigo e o novo conviverem.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/router/dispatchers/human.py` e `agent.py`: os dois roteiros a juntar.
- `src/py_sdd_toolkit/cli/router/executor.py`: registro, validação da entrada e execução.
- `src/py_sdd_toolkit/cli/runner/factory.py`: `CliRunnerFactory`, que vira `build_cli_runner()`.
- `src/py_sdd_toolkit/cli/formatters/error.py` e `cli/parser/argv.py`: das tasks 04 e 09, usados como estão.
- `src/py_sdd_toolkit/cli/parser/stdin.py`: da task 09. Só o tipo do stream muda; a leitura fica igual.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] sai o aviso de transição; CliIO entra na linha de models.py, na seção 3
src/py_sdd_toolkit/
├── main.py                # [A] build_cli_runner(modo).run(argv)
└── cli/
    ├── __init__.py        # [A] fica vazio
    ├── models.py          # [A] recebe CliIO, com os três streams obrigatórios; stdin aceita None
    ├── formatters/
    │   ├── __init__.py    # [A] só o import do protocolo
    │   ├── models.py      # [A] sai ResultFormatterProtocol
    │   └── protocols.py   # [C] ResultFormatterProtocol, sem mudança
    ├── parser/
    │   ├── __init__.py    # [A] sai CliCommandBindingProtocol
    │   ├── models.py      # [A] sai CliCommandBindingProtocol; import de ResultFormatterProtocol
    │   └── stdin.py       # [A] StdinPort | None vira TextIO | None; o import deixa de ser só de tipagem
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
    ├── test_models.py, formatters/, parser/, utils/   # [A] sai a verificação da fachada de cli/;
    │                                                  #     formatters/ e parser/: ver a seção 4
    ├── router/                 # [D] ver a seção 4
    └── runner/test_runner.py   # [A] reescrito para o CliRunner novo
```

## 4. Testes que mudam
- `tests/cli/router/`: sai inteiro. O que era comportamento passa para `test_runner.py`:
  - bindings próprios de `parse_args` e `render` nos dois modos;
  - `render` próprio ignorado em `--json` e em erro;
  - próxima ação escrita no formato de cada modo;
  - `schema` de ação inexistente e de ação com `render` próprio.
- `test_runner.py`: saem os testes de `CliModeSpec`, de `CliBootstrapErrorHandler`, dos protocolos, dos modos avulsos e do `__call__` que só repassa (`test_runner_protocols_and_thin_call_delegation`). Fica, reescrito, o do contexto sem `ActionRegistry`, que entra pelo `context_factory` do `CliRunner`.
- Os testes de fachada de `cli/` perdem as linhas sobre `cli`. As das unidades continuam.
- `test_parser.py`: sai `CliCommandBindingProtocol`, da fachada esperada de `parser/` e da anotação dos dois testes de binding. As outras asserções não mudam.
- `test_formatters.py`: `ResultFormatterProtocol` passa a ser importado de `formatters/protocols.py`.
- `test_stdin.py`: os `stdin` falsos passam a ser `TextIO` (por exemplo, herdando de `io.StringIO`), para o `mypy` aceitar. Casos e asserções não mudam.

## 5. Snippets

**Streams.** Sem valor padrão, porque quem monta sempre passa os três. `stdin` é `None` quando o processo começa com ele fechado, e `AgentPayloadReader` trata isso como sem entrada (task 09). O tipo diz isso para ninguém ler `stdin` sem conferir.

```python
# src/py_sdd_toolkit/cli/models.py
@dataclass(frozen=True)
class CliIO:
    stdin: TextIO | None   # None: stdin fechado
    stdout: TextIO
    stderr: TextIO
```

**Pedido.** O que cada modo entrega ao passo comum. O payload é lido só depois de o comando ser conhecido e existir no registro, para o erro sair com o nome certo e ação inexistente não esperar `stdin`. Em pedido de `schema`, `formatter` é o JSON padrão, e não o `render` do binding: a resposta de `schema` é igual para toda ação, como hoje.

```python
# src/py_sdd_toolkit/cli/runner/models.py
@dataclass(frozen=True)
class CliRequest:
    command: str
    read_payload: Callable[[], str | Mapping[str, Any]]
    formatter: ResultFormatterProtocol
    wants_schema: bool = False
```

**Escolha do modo.** Os dois métodos dizem só o que é próprio de cada um: como ler e como responder em caso de erro.

```python
# src/py_sdd_toolkit/cli/runner/runner.py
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

**Passo comum.** O `try` só tem o caminho feliz: montar, ler, executar e escrever. A escrita fica dentro dele porque ainda dá para responder se ela falhar: com `stdout` em `latin-1` e um `✓` no resultado, sai o envelope de `INTERNAL_ERROR`, com saída `3`, como hoje. Ctrl+C não é `Exception` e passa direto.

`_solve_command()` é a tabela 4.2 da `SPEC.md`: olha o que já ficou pronto quando o erro aconteceu. Por isso `registry` e `request` começam em `None`. O teste é pelo `registry`, e não pelo `context`, porque contexto sem `ActionRegistry` também responde `bootstrap`.

```python
# src/py_sdd_toolkit/cli/runner/runner.py
    def _respond(self, read_request, *, unknown_command, error_formatter, error_stream) -> int:
        registry: ActionRegistry | None = None
        request: CliRequest | None = None
        try:
            context = self._context_factory()
            registry = self._require_registry(context)
            request = read_request()
            result = self._execute(request, context, registry)
            return self._write(result, request.formatter, self._io.stdout)
        except Exception as exc:
            self._print_unexpected(exc)
            command = self._solve_command(registry, request, unknown_command)
            return self._write(build_error_result(command, exc), error_formatter, error_stream)

    def _solve_command(self, registry, request, unknown_command) -> str:
        """Nome que o erro leva, conforme até onde a execução chegou."""
        if registry is None:
            return "bootstrap"  # o contexto não ficou pronto
        if request is None:
            return unknown_command  # argv sem comando válido
        return request.command

    def _print_unexpected(self, exc: Exception) -> None:
        """Traceback só do que ninguém previu: `ApplicationError` já traz código e mensagem."""
        if not isinstance(exc, ApplicationError):
            traceback.print_exception(exc, file=self._io.stderr)

    def _write(self, result, formatter, stream) -> int:
        stream.write(f"{formatter(result)}\n")
        return resolve_exit_code(result.status)
```

**Execução.** `schema` responde sem ler payload nem montar o caso de uso.

```python
# src/py_sdd_toolkit/cli/runner/runner.py
    def _execute(self, request, context, registry) -> ExecutionResult[Any]:
        descriptor = registry.get(request.command)
        if request.wants_schema:
            return self._build_schema_result(request.command, registry)
        input_dto = ActionInputValidator()(descriptor, request.read_payload())
        return descriptor.run(context, input_dto)
```

**Montagem.** Só assinatura. Os streams são lidos de `sys` a cada chamada, e os bindings padrão são dois mapeamentos imutáveis, hoje vazios.

```python
# src/py_sdd_toolkit/cli/runner/factory.py
def build_cli_runner(
    mode: CliMode,
    *,
    human_bindings: Mapping[str, CliHumanCommandBinding] = HUMAN_BINDINGS,
    agent_bindings: Mapping[str, CliAgentCommandBinding] = AGENT_BINDINGS,
) -> CliRunner: ...
```

O construtor recebe tudo pronto. É por ele que o teste troca o contexto e os streams.

```python
# src/py_sdd_toolkit/cli/runner/runner.py
class CliRunner:
    def __init__(
        self,
        *,
        mode: CliMode,
        context_factory: Callable[[], SharedContext],
        io: CliIO,
        human_bindings: Mapping[str, CliHumanCommandBinding],
        agent_bindings: Mapping[str, CliAgentCommandBinding],
    ) -> None: ...
```

Para detalhar: `_run_agent()`, `_read_human_request()`, `_read_agent_request()`, `_require_registry()` e `_build_schema_result()`.

## 6. Critérios de conclusão
- [ ] O `command` do erro segue a tabela 4.2 da `SPEC.md` nos dois modos: `bootstrap`, `cli` ou `agent`, e o comando chamado.
- [ ] Contexto sem `ActionRegistry` responde `bootstrap` e `INTERNAL_ERROR`.
- [ ] Bindings próprios valem nos dois modos. `render` próprio não é usado em `--json`, em erro nem em `schema`.
- [ ] Texto: sucesso em `stdout` e erro em `stderr`. JSON: tudo em `stdout`.
- [ ] Sucesso que `stdout` não consegue codificar responde `INTERNAL_ERROR`, com o comando chamado e saída `3`.
- [ ] Ação inexistente responde "Ação não registrada" sem ler `stdin`, mesmo com ele ilegível. Resolve o que a task 09 deixa pendente: até aqui, `stdin` é lido antes de consultar o registro, e o erro que sai é o da leitura.
- [ ] `sdd_agent` com `stdin` fechado e sem `--input` continua executando a ação com `{}`, e `schema` continua respondendo.
- [ ] Exceção em `parse_args` ou em `render` de um binding responde com o comando chamado.
- [ ] `grep -rn "except " src/py_sdd_toolkit/cli` só acha o `CliRunner` e `parser/stdin.py`, que troca um erro por outro e não monta resposta.
- [ ] `cli/router/` e `tests/cli/router/` não existem, `cli/__init__.py` está vazio e `tests/` espelha `src/`.
- [ ] `CliCommandBindingProtocol` não existe em `src/` nem em `tests/`, e `grep -rnE "\(Protocol[\[)]" src/py_sdd_toolkit/cli` só acha `ResultFormatterProtocol`, em `formatters/protocols.py`.
- [ ] Nenhum nome da tabela 3.3 da `IDEACAO.md` que sai existe em `src/`.
- [ ] O aviso de transição saiu do `architecture.md`, e o documento bate com o código.
- [ ] Todo `# sdd-task:` de `src/` está no topo, sem repetição e com caminho que existe.
- [ ] Os testes das tasks 02 e 09 em `test_main.py` passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam, e `pyproject.toml` e `uv.lock` não mudaram desde a `base_commit`.

## 7. A conferir
- Ação inexistente com `stdin` ilegível responde "Ação não registrada", porque o registro é consultado antes da leitura.
- O número de testes fica perto de 15. Se passar, `sdd-tdd` pede sua liberação.
