---
approved: true
implemented: true
task_type: task
spec_version: 7
depends_on:
  - 00_01_09_action_registry
  - 00_01_10_contexto_e_container
  - 00_01_11_cli_models_e_formatter
allowed_wiring_files:
  - src/py_sdd_toolkit/cli/__init__.py
fast_track: false
---

# Task 12: Roteador CLI Dual por Composição (`cli/router/`)

## 1. Objetivo
Implementar o subpacote composicional `cli/router/` para despachar comandos sobre o mesmo `ActionRegistry` nos modos da CLI de forma extensível (Open/Closed), com separação estrita de responsabilidades e tratamento simétrico de `stdin`, `stdout` e `stderr`:

- **`CliRouter` puro por composição:** mantém um registry `Mapping[CliMode, CliModeDispatcherProtocol]` e expõe unicamente `dispatch(mode, argv, *, io=None) -> int`, sem métodos hardcoded por modo e sem conhecer `SharedContext`, `ActionRegistry` ou formatters concretos.
- **Streams simétricos (`cli/router/streams/`):** contratos mínimos (`StdinPort`, `OutputStreamPort`), Null Objects seguros (`NullStdin`, `NullOutputStream`), `CliIO` isolado de `sys.*` por padrão e estratégias *callable* (`PassthroughStdinResolver` como função identidade para modos sem `stdin`, `AgentStdinResolver` para `--input`/pipe/`"{}"`, `StdoutWriter`, `StderrWriter` e `NoOpOutputWriter`).
- **Emissão composicional (`cli/router/emitters/`):** tradutor único `map_application_error` preservando `status` (`BLOCKED`, `CORRUPTED`, `ERROR`) e `CliResultEmitter` compondo formatters e writers para resultado e erro.
- **Parsers puros de `argv` (`cli/router/parsers/`):** `HumanArgvParser` (extrai `--json` em qualquer posição, ação opcional e argumentos) e `AgentArgvParser` (detecta `schema <acao>` / `<acao> --schema`, extrai ação e `--input`, rejeitando flags inválidas).
- **Pipeline único (`CliActionExecutor`) + Dispatchers por modo (`HumanModeDispatcher` e `AgentModeDispatcher`) + Fábrica (`CliRouterFactory`):** todos os *callables* usam `__call__` exclusivamente como despachante enxuto sem lógica de negócio, delegando para métodos privados com nomes semânticos.

## 2. Dependências Prévias
- `00_01_09_action_registry` (fornece `ActionRegistry`, `ActionInputValidator` e `ActionDescriptor`).
- `00_01_10_contexto_e_container` (fornece `SharedContext` completo).
- `00_01_11_cli_models_e_formatter` (fornece `CliMode`, `cli/utils/`, `cli/formatters/` e `cli/parser/`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/` — `ApplicationError`, `BlockedActionError`, `ErrorCode`, `ExecutionError` (Task 01).
- `src/py_sdd_toolkit/app/results/` — `ResultProtocol`, `ExecutionResult`, `ExecutionResultFactory`, `ResultStatus` (Tasks 05–06).
- `src/py_sdd_toolkit/app/registry/actions/registry.py` e `input_validator.py` — `ActionRegistry` (`get`, `input_schema`) e `ActionInputValidator` (Task 09).
- `src/py_sdd_toolkit/app/context.py` — `SharedContext` (Task 10).
- `src/py_sdd_toolkit/cli/models.py`, `src/py_sdd_toolkit/cli/utils/`, `src/py_sdd_toolkit/cli/formatters/` e `src/py_sdd_toolkit/cli/parser/` — `CliMode`, `resolve_exit_code`, `ResultFormatterProtocol`, `JsonResultFormatter`, `HumanResultFormatter` e bindings `CliCommandBindingProtocol` / `CliHumanCommandBinding` / `CliAgentCommandBinding` (Task 11).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/cli/
├── __init__.py                         # [A] Wiring: reexportar fachada pública de cli/router no __all__
└── router/
    ├── __init__.py                     # [C] Fachada pública do subpacote (__all__)
    ├── models.py                       # [C] HumanInvocation, AgentSchemaRequest, AgentActionInvocation
    │                                   #     e alias AgentInvocation
    ├── ports.py                        # [C] CliResultEmitterProtocol e CliModeDispatcherProtocol
    ├── streams/
    │   ├── __init__.py                 # [C] Reexporta protocolos, CliIO, Null Objects, resolvers e writers
    │   ├── ports.py                    # [C] StdinPort, OutputStreamPort, StdinResolverProtocol,
    │   │                               #     StreamWriterProtocol
    │   ├── models.py                   # [C] CliIO (defaults: NullStdin, NullOutputStream, NullOutputStream)
    │   ├── null_stdin.py               # [C] NullStdin (read() -> "", isatty() -> True)
    │   ├── null_output.py              # [C] NullOutputStream (write(data) -> len(data))
    │   ├── passthrough_stdin.py        # [C] PassthroughStdinResolver[T] (função identidade de repasse)
    │   ├── agent_stdin.py              # [C] AgentStdinResolver (--input -> pipe não-TTY -> "{}")
    │   ├── stdout_writer.py            # [C] StdoutWriter (escreve linha em io.stdout)
    │   ├── stderr_writer.py            # [C] StderrWriter (escreve linha em io.stderr)
    │   └── noop_writer.py              # [C] NoOpOutputWriter (descarte silencioso de saída)
    ├── parsers/
    │   ├── __init__.py                 # [C] Reexporta HumanArgvParser e AgentArgvParser
    │   ├── human.py                    # [C] HumanArgvParser (__call__ -> _parse)
    │   └── agent.py                    # [C] AgentArgvParser (__call__ -> _parse)
    ├── emitters/
    │   ├── __init__.py                 # [C] Reexporta map_application_error e CliResultEmitter
    │   ├── error_mapper.py             # [C] map_application_error(action, exc) -> ExecutionResult[Never]
    │   └── emitter.py                  # [C] CliResultEmitter (composição de formatters e writers)
    ├── dispatchers/
    │   ├── __init__.py                 # [C] Reexporta HumanModeDispatcher e AgentModeDispatcher
    │   ├── human.py                    # [C] HumanModeDispatcher (__call__ -> _dispatch)
    │   └── agent.py                    # [C] AgentModeDispatcher (__call__ -> _dispatch)
    ├── executor.py                     # [C] CliActionExecutor (__call__ -> _build_input_dto + _execute_action;
    │                                   #     + input_schema)
    ├── router.py                       # [C] CliRouter (dispatch(mode, argv, *, io=None) com registry)
    └── factory.py                      # [C] CliRouterFactory (monta grafo padrão de CliRouter)
```

Todos os arquivos de `cli/router/` respeitam estritamente 1 classe (ou 1 função pura) por arquivo de comportamento, sem estado global mutável, sem dependência implícita de `sys.stdin`/`sys.stdout`/`sys.stderr` e sem lógica de negócio dentro de `__call__`. Todos os `Protocol`s em `ports.py` e `streams/ports.py` decoram seus métodos com `@abstractmethod`, e suas implementações concretas (`HumanModeDispatcher`, `AgentModeDispatcher`, `CliResultEmitter`, `NullStdin`, `NullOutputStream`, `PassthroughStdinResolver`, `AgentStdinResolver`, `StdoutWriter`, `StderrWriter` e `NoOpOutputWriter`) herdam explicitamente do respectivo protocolo para *enforcement* estático (`mypy --strict`) e em *runtime*, preservando *duck typing* estrutural para extensões externas.

## 5. Contratos e Snippets de Referência

### `cli/router/streams/ports.py`, `streams/models.py` e implementações de `streams/`
```python
from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol, TypeVar

if TYPE_CHECKING:
    from py_sdd_toolkit.cli.router.streams.models import CliIO

T = TypeVar("T")
TRawInput_contra = TypeVar("TRawInput_contra", contravariant=True)
TResolvedInput_co = TypeVar("TResolvedInput_co", covariant=True)


class StdinPort(Protocol):
    @abstractmethod
    def read(self, size: int = -1) -> str: ...

    @abstractmethod
    def isatty(self) -> bool: ...


class OutputStreamPort(Protocol):
    @abstractmethod
    def write(self, data: str) -> int: ...


class StdinResolverProtocol(Protocol[TRawInput_contra, TResolvedInput_co]):
    @abstractmethod
    def __call__(self, raw_input: TRawInput_contra, stdin: StdinPort) -> TResolvedInput_co: ...


class StreamWriterProtocol(Protocol):
    @abstractmethod
    def __call__(self, payload: str, *, io: CliIO) -> None: ...


@dataclass(frozen=True)
class CliIO:
    stdin: StdinPort = field(default_factory=NullStdin)
    stdout: OutputStreamPort = field(default_factory=NullOutputStream)
    stderr: OutputStreamPort = field(default_factory=NullOutputStream)


# Implementações concretas em seus respectivos arquivos (herança explícita dos protocolos):
class NullStdin(StdinPort): ...
class NullOutputStream(OutputStreamPort): ...
class PassthroughStdinResolver(StdinResolverProtocol[T, T]): ...
class AgentStdinResolver(StdinResolverProtocol[str | None, str]): ...
class StdoutWriter(StreamWriterProtocol): ...
class StderrWriter(StreamWriterProtocol): ...
class NoOpOutputWriter(StreamWriterProtocol): ...
```

### `cli/router/models.py` e `cli/router/ports.py`
```python
from abc import abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO


@dataclass(frozen=True)
class HumanInvocation:
    action: str | None
    args: tuple[str, ...]
    as_json: bool


@dataclass(frozen=True)
class AgentSchemaRequest:
    action: str


@dataclass(frozen=True)
class AgentActionInvocation:
    action: str
    raw_input: str | None


AgentInvocation = AgentSchemaRequest | AgentActionInvocation


class CliResultEmitterProtocol(Protocol):
    @abstractmethod
    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int: ...

    @abstractmethod
    def emit_error(self, action: str, exc: ApplicationError, *, io: CliIO) -> int: ...


class CliModeDispatcherProtocol(Protocol):
    @abstractmethod
    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int: ...
```

### `cli/router/emitters/error_mapper.py` e `cli/router/emitters/emitter.py`
```python
from typing import Any, Never

from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.router.ports import CliResultEmitterProtocol
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.router.streams.ports import StreamWriterProtocol
from py_sdd_toolkit.cli.utils import resolve_exit_code


def map_application_error(action: str, exc: ApplicationError) -> ExecutionResult[Never]:
    error = ExecutionError(
        code=exc.code,
        message=exc.message,
        violations=exc.violations,
        log_path=exc.log_path,
    )
    if exc.status == ResultStatus.CORRUPTED:
        return ExecutionResultFactory.corrupted(action=action, error=error, next_action=exc.next_action)
    if exc.status == ResultStatus.ERROR:
        return ExecutionResultFactory.failed(action=action, error=error, next_action=exc.next_action)
    return ExecutionResultFactory.blocked(action=action, error=error, next_action=exc.next_action)


class CliResultEmitter(CliResultEmitterProtocol):
    def __init__(
        self,
        *,
        default_formatter: ResultFormatterProtocol,
        error_formatter: ResultFormatterProtocol,
        result_writer: StreamWriterProtocol,
        error_writer: StreamWriterProtocol,
    ) -> None:
        self._default_formatter = default_formatter
        self._error_formatter = error_formatter
        self._result_writer = result_writer
        self._error_writer = error_writer

    def emit_result(
        self,
        result: ResultProtocol[Any],
        *,
        io: CliIO,
        renderer: ResultFormatterProtocol | None = None,
    ) -> int:
        formatter = renderer or self._default_formatter
        self._result_writer(formatter(result), io=io)
        return resolve_exit_code(result.status)

    def emit_error(self, action: str, exc: ApplicationError, *, io: CliIO) -> int:
        result = map_application_error(action, exc)
        self._error_writer(self._error_formatter(result), io=io)
        return resolve_exit_code(result.status)
```

### `cli/router/executor.py`
```python
from typing import Any, TypeVar

from pydantic import BaseModel

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.parser import CliCommandBindingProtocol

TInput = TypeVar("TInput")


class CliActionExecutor:
    def __init__(
        self,
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
    ) -> None:
        self._context = context
        self._action_registry = action_registry
        self._input_validator = input_validator or ActionInputValidator()

    def __call__(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        input_dto = self._build_input_dto(action_name, raw_input, binding)
        return self._execute_action(action_name, input_dto)

    def input_schema(self, action_name: str) -> dict[str, Any]:
        return self._action_registry.input_schema(action_name)

    def _build_input_dto(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> BaseModel:
        action = self._action_registry.get(action_name)
        parsed_payload = binding.parse_args(raw_input)
        return self._input_validator(action, parsed_payload)

    def _execute_action(
        self,
        action_name: str,
        input_dto: BaseModel,
    ) -> ResultProtocol[Any]:
        action = self._action_registry.get(action_name)
        orchestrator = action.orchestrator_factory(self._context)
        return orchestrator.execute(input_dto)
```

### `cli/router/dispatchers/human.py` e `cli/router/dispatchers/agent.py`
```python
class HumanModeDispatcher(CliModeDispatcherProtocol):
    def __init__(
        self,
        *,
        executor: CliActionExecutor,
        argv_parser: HumanArgvParser,
        stdin_resolver: StdinResolverProtocol[tuple[str, ...], Sequence[str]],
        human_emitter: CliResultEmitterProtocol,
        json_emitter: CliResultEmitterProtocol,
        bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None = None,
    ) -> None: ...

    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        return self._dispatch(argv, io)

    def _dispatch(self, argv: Sequence[str], io: CliIO) -> int:
        invocation = self._argv_parser(argv)
        emitter = self._select_emitter(invocation.as_json)
        try:
            return self._dispatch_invocation(invocation, emitter, io)
        except ApplicationError as exc:
            return emitter.emit_error(invocation.action or "cli", exc, io=io)

    def _dispatch_invocation(
        self,
        invocation: HumanInvocation,
        emitter: CliResultEmitterProtocol,
        io: CliIO,
    ) -> int:
        action = self._require_action(invocation)
        resolved_args = self._stdin_resolver(invocation.args, io.stdin)
        binding = self._resolve_binding(action)
        result = self._executor(action, resolved_args, binding)
        renderer = self._resolve_renderer(invocation.as_json, binding)
        return emitter.emit_result(result, io=io, renderer=renderer)

    def _require_action(self, invocation: HumanInvocation) -> str:
        if not invocation.action:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message="Subcomando obrigatório não informado.",
            )
        return invocation.action

    def _select_emitter(self, as_json: bool) -> CliResultEmitterProtocol:
        return self._json_emitter if as_json else self._human_emitter

    def _resolve_renderer(
        self,
        as_json: bool,
        binding: CliCommandBindingProtocol[Sequence[str]],
    ) -> ResultFormatterProtocol | None:
        return None if as_json else binding.render

    def _resolve_binding(self, action: str) -> CliCommandBindingProtocol[Sequence[str]]:
        return self._bindings.get(action) or CliHumanCommandBinding(action=action)


class AgentModeDispatcher(CliModeDispatcherProtocol):
    def __init__(
        self,
        *,
        executor: CliActionExecutor,
        argv_parser: AgentArgvParser,
        stdin_resolver: StdinResolverProtocol[str | None, str],
        emitter: CliResultEmitterProtocol,
        bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> None: ...

    def __call__(self, argv: Sequence[str], *, io: CliIO) -> int:
        return self._dispatch(argv, io)

    def _dispatch(self, argv: Sequence[str], io: CliIO) -> int:
        invocation: AgentInvocation | None = None
        try:
            invocation = self._argv_parser(argv)
            return self._solve_invocation(invocation, io)
        except ApplicationError as exc:
            return self._emit_error(invocation, exc, io)

    def _solve_invocation(self, invocation: AgentInvocation, io: CliIO) -> int:
        if isinstance(invocation, AgentSchemaRequest):
            return self._dispatch_schema(invocation.action, io)
        return self._dispatch_action(invocation, io)

    def _dispatch_schema(self, action: str, io: CliIO) -> int:
        schema = self._executor.input_schema(action)
        result = ExecutionResultFactory.ok(
            action=action,
            data={"action": action, "json_schema": schema},
        )
        return self._emitter.emit_result(result, io=io)

    def _dispatch_action(self, invocation: AgentActionInvocation, io: CliIO) -> int:
        raw_payload = self._stdin_resolver(invocation.raw_input, io.stdin)
        binding = self._resolve_binding(invocation.action)
        result = self._executor(invocation.action, raw_payload, binding)
        return self._emitter.emit_result(result, io=io, renderer=binding.render)

    def _emit_error(
        self,
        invocation: AgentInvocation | None,
        exc: ApplicationError,
        io: CliIO,
    ) -> int:
        action = invocation.action if invocation is not None else "agent"
        return self._emitter.emit_error(action, exc, io=io)

    def _resolve_binding(self, action: str) -> CliCommandBindingProtocol[str]:
        return self._bindings.get(action) or CliAgentCommandBinding(action=action)
```

### `cli/router/router.py` e `cli/router/factory.py`
```python
class CliRouter:
    def __init__(self, *, dispatchers: Mapping[CliMode, CliModeDispatcherProtocol]) -> None:
        self._dispatchers: dict[CliMode, CliModeDispatcherProtocol] = dict(dispatchers)

    def dispatch(
        self,
        mode: CliMode,
        argv: Sequence[str],
        *,
        io: CliIO | None = None,
    ) -> int:
        dispatcher = self._dispatchers.get(mode)
        if dispatcher is None:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Modo CLI não suportado: {mode.value}.",
            )
        return dispatcher(argv, io=io or CliIO())


class CliRouterFactory:
    @staticmethod
    def create(
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
        human_bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None = None,
        agent_bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> CliRouter: ...
```

## 6. Critérios Objetivos de Conclusão
1. `CliRouter` despacha exclusivamente via `dispatch(mode, argv, *, io=None)` sobre seu registry `Mapping[CliMode, CliModeDispatcherProtocol]` (suportando injeção de dispatchers customizados que implementem o protocolo e lançando `BlockedActionError(INVALID_ARGUMENT)` para modo não registrado).
2. `CliIO()` usa `NullStdin`, `NullOutputStream` e `NullOutputStream` como defaults seguros (sem ler de `sys.stdin` nem escrever em `sys.stdout`/`sys.stderr`); `PassthroughStdinResolver` opera como função identidade, `AgentStdinResolver` prioriza `--input` -> pipe não-TTY -> `"{}"`, e `StdoutWriter`/`StderrWriter`/`NoOpOutputWriter` roteiam a saída explicitamente.
3. No modo `CliMode.AGENT` (via `CliRouterFactory.create(...)`), `schema <action>` e `<action> --schema` retornam `exit_code = 0` com envelope JSON (`status == "ok"`, `data == {"action": <action>, "json_schema": <schema>}`); comandos com `--input`, `stdin` não-TTY ou omitido/TTY (`NullStdin`) validam o `InputDTO`, executam o orquestrador e emitem exclusivamente um único objeto JSON válido em `io.stdout` (sem prompts interativos).
4. Erros de ação inexistente, argumentos/flags inválidos, JSON/schema inválido ou qualquer `ApplicationError` (`BLOCKED`, `CORRUPTED`, `ERROR`) no modo `CliMode.AGENT` preservam o `status` e `exit_code` correspondentes (`1`, `2`, `3`) com envelope JSON válido em `io.stdout` e nada em `io.stderr`.
5. No modo `CliMode.HUMAN`, `--json` (antes ou depois do subcomando, inclusive sem subcomando) emite o envelope JSON canônico em `io.stdout` (sucesso e `ApplicationError`); sem `--json`, renderiza sucesso via `binding.render(result)` em `io.stdout` e `ApplicationError` via `HumanResultFormatter` em `io.stderr` com o `exit_code` correspondente.
6. Todos os `Protocol`s de `cli/router/` decoram seus métodos com `@abstractmethod` e suas implementações concretas herdam explicitamente do respectivo protocolo; todos os *callables* de `cli/router/` delegam `__call__` a métodos privados semânticos (sem lógica de negócio no corpo de `__call__`), e a suíte cobre 5 a 10 testes unitários em `tests/cli/test_router.py` com `ruff` e `mypy --strict` limpos.
