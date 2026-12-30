---
status: draft
task_type: task
spec_version: 3
depends_on:
  - 00_04_04_resposta_de_erro_unica
allowed_existing_files:
  - src/py_sdd_toolkit/cli/__init__.py
  - src/py_sdd_toolkit/cli/parser/__init__.py
  - src/py_sdd_toolkit/cli/parser/human.py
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
---

# Task 09: Leitura da entrada

## 1. Objetivo
Pôr em `cli/parser/` a leitura de `argv` e de `stdin` dos dois modos, em funções. A entrada ruim passa a ser tratada como problema da entrada:
- `sdd_agent` com `stdin` fechado ou com bytes inválidos responde `INVALID_ARGUMENT`, e não erro interno (defeito 6);
- `sdd <acao> --x y`, em ação sem binding próprio, responde `INVALID_ARGUMENT` em vez de descartar os argumentos (defeito 7).

A unidade é a borda `cli/`, na parte que lê a entrada. O roteiro dos dispatchers não muda.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/router/parsers/human.py` e `agent.py`: a leitura de `argv` de hoje.
- `src/py_sdd_toolkit/cli/router/streams/agent_stdin.py`: `--input`, depois pipe, depois `{}`.
- `src/py_sdd_toolkit/cli/parser/human.py`: `_default_parse_human_args`, que descarta os argumentos.

## 3. Arquivos
```text
src/py_sdd_toolkit/cli/
├── __init__.py                  # [A] saem os nomes removidos
├── parser/
│   ├── __init__.py              # [A] exporta as três funções e as duas invocações
│   ├── argv.py                  # [C] HumanInvocation, AgentInvocation e a leitura de argv
│   ├── stdin.py                 # [C] read_agent_payload()
│   └── human.py                 # [A] sem binding, argumento é recusado
└── router/
    ├── __init__.py              # [A] saem os nomes removidos
    ├── factory.py               # [A] não monta mais parser nem resolver
    ├── models.py                # [D] as invocações vão para parser/argv.py
    ├── dispatchers/{agent,human}.py       # [A] chamam as funções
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
    └── router/
        ├── test_router.py                     # [A] só imports
        ├── dispatchers/test_dispatchers.py    # [A] montagem dos dispatchers
        ├── parsers/test_parsers.py            # [D] vai para parser/test_argv.py
        └── streams/test_streams.py            # [A] ver a seção 4
```

## 4. Testes que mudam
- Os três de `test_parsers.py`: vão para `test_argv.py`, com os mesmos casos e chamando as funções.
- `test_stdin_resolvers_passthrough_and_agent_precedence`: vai para `test_stdin.py`, sem o passthrough.
- `test_cli_human_command_binding_defaults_custom_callables_and_immutability`: fixava o defeito 7 (`parse_args(["--qualquer", "valor"]) == {}`). Passa a esperar `{}` só sem argumentos.

## 5. Snippets

**`argv` do `sdd_agent`.** Cada formato aceito é uma linha do `match`, na ordem em que vale. Token vazio ou começado por `-` não é nome de ação. Erro aqui sai com `command` igual a `agent`, porque ainda não há comando.

```python
def parse_agent_argv(argv: Sequence[str]) -> AgentInvocation:
    match list(argv):
        case []:
            raise _invalid("Subcomando obrigatório não informado.")
        case ["schema", action]:
            return AgentInvocation(action=_check_action(action), wants_schema=True)
        case ["schema", *_]:
            raise _invalid("Uso esperado: schema <acao>.")
        case [action, "--schema"]:
            return AgentInvocation(action=_check_action(action), wants_schema=True)
        case [action]:
            return AgentInvocation(action=_check_action(action))
        case [action, "--input", raw_input]:
            return AgentInvocation(action=_check_action(action), raw_input=raw_input)
        case [action, *_]:
            raise _invalid(f"Argumentos inválidos para ação '{_check_action(action)}'.")
    raise _invalid("Argumentos inválidos.")   # inalcançável; o mypy exige
```

**`stdin` do `sdd_agent`.** Com `--input`, `stdin` nem é tocado. `ValueError` cobre stream fechado e byte inválido (`UnicodeDecodeError`).

```python
def read_agent_payload(raw_input: str | None, stdin: StdinPort | None) -> str:
    if raw_input is not None:
        return raw_input
    if stdin is None:
        raise _unreadable_stdin("stdin fechado")
    try:
        piped = "" if stdin.isatty() else stdin.read()
    except (OSError, ValueError) as exc:
        raise _unreadable_stdin(str(exc)) from exc
    return piped if piped.strip() else "{}"
```

**`sdd` sem binding.** É o `parse_args` padrão de `CliHumanCommandBinding`. Ação desconhecida continua respondendo "Ação não registrada", porque o registro é consultado antes.

```python
def _reject_args(args: Sequence[str]) -> Mapping[str, Any]:
    if args:
        raise BlockedActionError(
            code=ErrorCode.INVALID_ARGUMENT,
            message=f"Esta ação não aceita argumentos: {' '.join(args)}.",
        )
    return {}
```

Para detalhar: `parse_human_argv()`, `_check_action()` e `_unreadable_stdin()`.

## 6. Critérios de conclusão
- [ ] `--json` vale em qualquer posição, e os outros argumentos chegam na ordem.
- [ ] Os formatos do `sdd_agent` e os erros de hoje continuam iguais, com `command` igual a `agent` nos erros.
- [ ] A ordem `--input`, pipe, `{}` se mantém. Com `--input`, `stdin` não é lido.
- [ ] Pela `main_agent`, `stdin` fechado e bytes inválidos respondem `INVALID_ARGUMENT`, com o comando chamado, exit code `1` e `stderr` vazio.
- [ ] Pela `main`, argumento em ação sem binding responde `INVALID_ARGUMENT` e exit code `1`. Sem argumento, a ação roda.
- [ ] `schema` funciona com `stdin` fechado.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 7. A conferir
Um agente que chama `sdd_agent <acao>` com `stdin` fechado e sem `--input` passa a ser bloqueado, em vez de rodar com `{}`. É o que a seção 4.2 da `SPEC.md` pede.
