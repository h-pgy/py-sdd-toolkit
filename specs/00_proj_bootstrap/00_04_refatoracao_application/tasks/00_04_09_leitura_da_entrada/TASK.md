---
status: approved
task_type: task
spec_version: 5
depends_on:
  - 00_04_04_resposta_de_erro_unica
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/cli/__init__.py
  - src/py_sdd_toolkit/cli/parser/__init__.py
  - src/py_sdd_toolkit/cli/parser/agent.py
  - src/py_sdd_toolkit/cli/parser/human.py
  - src/py_sdd_toolkit/cli/parser/models.py
  - src/py_sdd_toolkit/cli/router/__init__.py
  - src/py_sdd_toolkit/cli/router/factory.py
  - src/py_sdd_toolkit/cli/router/models.py
  - src/py_sdd_toolkit/cli/router/dispatchers/agent.py
  - src/py_sdd_toolkit/cli/router/dispatchers/human.py
  - src/py_sdd_toolkit/cli/router/parsers/__init__.py
  - src/py_sdd_toolkit/cli/router/parsers/agent.py
  - src/py_sdd_toolkit/cli/router/parsers/human.py
  - src/py_sdd_toolkit/cli/router/streams/__init__.py
  - src/py_sdd_toolkit/cli/router/streams/agent_stdin.py
  - src/py_sdd_toolkit/cli/router/streams/models.py
  - src/py_sdd_toolkit/cli/router/streams/passthrough_stdin.py
  - src/py_sdd_toolkit/cli/router/streams/ports.py
  - tests/conftest.py
  - tests/test_main.py
  - tests/cli/parser/test_parser.py
  - tests/cli/router/test_router.py
  - tests/cli/router/dispatchers/test_dispatchers.py
  - tests/cli/router/parsers/test_parsers.py
  - tests/cli/router/streams/test_streams.py
  - tests/cli/utils/test_utils.py
---

# Task 09: Leitura da entrada

## 1. Objetivo
Pôr em `cli/parser/` a leitura de `argv` e de `stdin` dos dois modos, sem as factories e os resolvers de hoje. A entrada ruim deixa de virar erro interno ou de ser ignorada:
- `sdd_agent` com `stdin` fechado e sem `--input` roda com `{}`: não há entrada (defeito 6);
- `sdd_agent` com bytes inválidos em `stdin` responde `INVALID_ARGUMENT` (defeito 6);
- `sdd <acao> --x y`, em ação sem binding próprio, responde `INVALID_ARGUMENT` em vez de descartar os argumentos (defeito 7).

A unidade é a borda `cli/`, na parte que lê a entrada. O roteiro dos dispatchers não muda.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/router/parsers/human.py` e `agent.py`: a leitura de `argv` de hoje.
- `src/py_sdd_toolkit/cli/router/streams/agent_stdin.py`: `--input`, depois pipe, depois `{}`.
- `src/py_sdd_toolkit/cli/parser/human.py`: `_default_parse_human_args`, que descarta os argumentos.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] `stdin` fechado sai da lista de entrada ruim, em "Comandos e entrada"
src/py_sdd_toolkit/cli/
├── __init__.py                  # [A] saem os nomes removidos
├── parser/
│   ├── __init__.py              # [A] exporta as três leituras e as duas invocações
│   ├── models.py                # [A] recebe as duas invocações e os dois bindings; só dados
│   ├── defaults.py              # [C] reject_args() e keep_payload(), os padrões de parse_args
│   ├── argv.py                  # [C] só a leitura: AgentArgvParser e parse_human_argv()
│   ├── stdin.py                 # [C] AgentPayloadReader
│   └── {human,agent}.py         # [D] trocados por models.py e defaults.py
└── router/
    ├── __init__.py              # [A] saem os nomes removidos
    ├── factory.py               # [A] não monta mais parser nem resolver
    ├── models.py                # [D] as invocações vão para parser/models.py
    ├── dispatchers/{agent,human}.py       # [A] chamam as leituras de parser/
    ├── parsers/{__init__,agent,human}.py  # [D] trocados por parser/argv.py
    └── streams/
        ├── __init__.py          # [A] saem os nomes removidos
        ├── agent_stdin.py       # [D] trocado por parser/stdin.py
        ├── passthrough_stdin.py # [D] só repassava o valor
        ├── models.py            # [A] CliIO.stdin aceita None: o Python o deixa assim se fechado
        └── ports.py             # [A] sai StdinResolverProtocol
tests/
├── conftest.py                  # [A] run_cli aceita stdin fechado ou ilegível
├── test_main.py                 # [A] testes novos da entrada ruim
└── cli/
    ├── parser/{test_argv,test_stdin}.py       # [C]
    ├── parser/test_parser.py                  # [A] ver a seção 4
    ├── utils/test_utils.py                    # [A] teste novo: as flags da próxima ação escapam comando de shell
    └── router/
        ├── test_router.py                     # [A] só o import dos bindings
        ├── dispatchers/test_dispatchers.py    # [A] montagem dos dispatchers e import dos bindings
        ├── parsers/test_parsers.py            # [D] vai para parser/test_argv.py
        └── streams/test_streams.py            # [A] ver a seção 4
```

## 4. Testes que mudam
- Os três de `test_parsers.py`: vão para `test_argv.py`, com os mesmos casos, chamando `parse_human_argv()` e `AgentArgvParser`. Os dois tipos de invocação do agente viram `AgentInvocation`.
- `test_stdin_resolvers_passthrough_and_agent_precedence`: vai para `test_stdin.py`, sem o passthrough.
- `test_cli_human_command_binding_defaults_custom_callables_and_immutability`: fixava o defeito 7 (`parse_args(["--qualquer", "valor"]) == {}`). Passa a esperar `{}` só sem argumentos.
- `test_parser.py`, `test_router.py` e `test_dispatchers.py`: os bindings passam a ser importados de `cli/parser/models.py`.

## 5. Snippets

**Pedido do `sdd_agent`.** Um tipo só, no lugar de `AgentSchemaRequest` e `AgentActionInvocation`. `wants_schema` junto com `raw_input` não faz sentido, e o parser nunca cria essa combinação. Fica em `models.py`, com `HumanInvocation`, que não muda: `argv.py` só lê.

```python
# src/py_sdd_toolkit/cli/parser/models.py
@dataclass(frozen=True)
class AgentInvocation:
    action: str
    raw_input: str | None = None   # None: sem --input
    wants_schema: bool = False
```

**`argv` do `sdd_agent`.** `parse()` é o roteiro: decide se o pedido é de schema ou de ação. Cada tipo de pedido tem um método, que conhece os próprios formatos. Erro aqui sai com `command` igual a `agent`, porque ainda não há comando.

```python
# src/py_sdd_toolkit/cli/parser/argv.py
class AgentArgvParser:
    """Lê o `argv` do `sdd_agent`: um pedido de schema ou um pedido de ação."""

    def parse(self, argv: Sequence[str]) -> AgentInvocation:
        if not argv:
            raise _invalid("Subcomando obrigatório não informado.")
        if self._is_schema_request(argv):
            return self._parse_schema_request(argv)
        return self._parse_action_request(argv)

    def _is_schema_request(self, argv: Sequence[str]) -> bool:
        """`schema <acao>` ou `<acao> --schema`."""
        first, *rest = argv
        return first == "schema" or rest == ["--schema"]

    def _parse_schema_request(self, argv: Sequence[str]) -> AgentInvocation:
        first, *rest = argv
        if first == "schema" and len(rest) != 1:
            raise _invalid("Uso esperado: schema <acao>.")
        action = rest[0] if first == "schema" else first
        self._check_action_name(action)
        return AgentInvocation(action=action, wants_schema=True)

    def _parse_action_request(self, argv: Sequence[str]) -> AgentInvocation:
        """`<acao>` ou `<acao> --input <json>`."""
        action, *options = argv
        self._check_action_name(action)
        if not options:
            return AgentInvocation(action=action)
        flag, *values = options
        if flag == "--input" and len(values) == 1:
            return AgentInvocation(action=action, raw_input=values[0])
        raise _invalid(f"Argumentos inválidos para ação '{action}'.")

    def _check_action_name(self, action: str) -> None:
        if not action or action.startswith("-"):
            raise _invalid(f"Subcomando inválido: {action!r}.")
```

**`stdin` do `sdd_agent`.** `read()` é a ordem de precedência. `_read_pipe()` trata `stdin` fechado como sem entrada, igual a `</dev/null`, e transforma falha de leitura em `INVALID_ARGUMENT`: `ValueError` cobre o byte inválido (`UnicodeError`). `_read_valid_text()` existe porque, com locale `C` ou `C.UTF-8`, ou sem locale (comum em container), o Python troca o byte inválido por um caractere substituto em vez de falhar.

`StdinPort` é importado só para a tipagem: `cli/router/` importa este arquivo, e o import normal fecharia um ciclo. A task 10 troca o tipo por `TextIO` e desfaz isso.

```python
# src/py_sdd_toolkit/cli/parser/stdin.py
from __future__ import annotations

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.ports import StdinPort


class AgentPayloadReader:
    """Lê o payload do `sdd_agent`: `--input`, depois pipe, depois `{}`."""

    def __init__(self, stdin: StdinPort | None) -> None:
        self._stdin = stdin   # None: o processo começou com stdin fechado

    def read(self, raw_input: str | None) -> str:
        if raw_input is not None:
            return raw_input
        piped = self._read_pipe()
        return piped if piped.strip() else "{}"

    def _read_pipe(self) -> str:
        if self._stdin is None:
            return ""
        try:
            return "" if self._stdin.isatty() else self._read_valid_text(self._stdin)
        except (OSError, ValueError) as exc:
            raise _unreadable_stdin(str(exc)) from exc

    def _read_valid_text(self, stdin: StdinPort) -> str:
        text = stdin.read()
        text.encode()   # em locale C, read() aceita byte inválido; encode() não
        return text
```

**`argv` do `sdd`.** É o parser do modo humano. É função porque só separa `--json` do resto, sem decisão. Quem entende os argumentos é o binding da ação.

```python
# src/py_sdd_toolkit/cli/parser/argv.py
def parse_human_argv(argv: Sequence[str]) -> HumanInvocation:
    """Lê o `argv` do `sdd`: `--json` em qualquer posição, a ação e os argumentos dela."""
    as_json = "--json" in argv
    tokens = [token for token in argv if token != "--json"]
    if not tokens:
        return HumanInvocation(action=None, args=(), as_json=as_json)
    action, *args = tokens
    return HumanInvocation(action=action, args=tuple(args), as_json=as_json)
```

**Bindings.** O binding diz como uma ação entende os próprios argumentos e como mostra o resultado. Os dois são dados imutáveis e ficam em `models.py`, junto do protocolo deles. `models.py` não tem função.

```python
# src/py_sdd_toolkit/cli/parser/models.py
@dataclass(frozen=True)
class CliHumanCommandBinding:
    """Como uma ação do `sdd` lê os argumentos e mostra o resultado."""

    action: str
    parse_args: Callable[[Sequence[str]], Mapping[str, Any]] = reject_args
    render: ResultFormatterProtocol = field(default_factory=HumanResultFormatter)


@dataclass(frozen=True)
class CliAgentCommandBinding:
    """Como uma ação do `sdd_agent` lê o JSON e mostra o resultado."""

    action: str
    parse_args: Callable[[str], str | Mapping[str, Any]] = keep_payload
    render: ResultFormatterProtocol = field(
        default_factory=lambda: JsonResultFormatter(mode=CliMode.AGENT)
    )
```

**Leitura padrão.** O que o binding usa quando a ação não define `parse_args`. Fica fora de `argv.py` porque `argv.py` importa `models.py`, e o import de volta fecharia um ciclo. Ação desconhecida continua respondendo "Ação não registrada", porque o registro é consultado antes.

```python
# src/py_sdd_toolkit/cli/parser/defaults.py
def reject_args(args: Sequence[str]) -> Mapping[str, Any]:
    """Padrão do `sdd`: a ação que não define como ler argumentos não aceita nenhum.

    `sdd status` devolve a entrada vazia, e a ação roda com os valores padrão.
    `sdd status --x y` é bloqueado, porque ninguém disse o que `--x` significa.
    """
    if args:
        raise BlockedActionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Esta ação não aceita argumentos: {' '.join(args)}.",
        )
    return {}


def keep_payload(raw_payload: str) -> str | Mapping[str, Any]:
    """Padrão do `sdd_agent`: o JSON segue como veio, para a validação da entrada."""
    return raw_payload
```

Para detalhar: `_invalid()`, em `parser/argv.py`, e `_unreadable_stdin()`, em `parser/stdin.py`. As duas só montam o `BlockedActionError` com `INVALID_ARGUMENT`.

## 6. Critérios de conclusão
- [ ] `--json` vale em qualquer posição, e os outros argumentos chegam na ordem.
- [ ] Os formatos do `sdd_agent` e os erros de hoje continuam iguais, com `command` igual a `agent` nos erros.
- [ ] A ordem `--input`, pipe, `{}` se mantém. Com `--input`, `stdin` não é lido.
- [ ] Pela `main_agent`, `stdin` fechado e sem `--input` executa a ação com `{}`, com exit code `0` e `stderr` vazio.
- [ ] Pela `main_agent`, bytes inválidos respondem `INVALID_ARGUMENT`, com o comando chamado, exit code `1` e `stderr` vazio. Os bytes inválidos são testados com o stream em `errors="strict"` e em `errors="surrogateescape"`, o do locale `C`.
- [ ] Pela `main`, argumento em ação sem binding responde `INVALID_ARGUMENT` e exit code `1`. Sem argumento, a ação roda.
- [ ] `schema` funciona com `stdin` fechado.
- [ ] Em `cli/parser/`, as invocações e os bindings estão em `models.py`, que não tem função, e `human.py` e `agent.py` não existem.
- [ ] O `architecture.md` não cita mais `stdin` fechado como entrada ruim e diz que ele vale como `{}`.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 7. A conferir
Ação inexistente com bytes inválidos em `stdin` ainda responde o erro da leitura, e não "Ação não registrada". A task 10 resolve, ao consultar o registro antes de ler.
