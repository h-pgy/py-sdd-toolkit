---
approved: true
implemented: true
task_type: task
spec_version: 8
depends_on:
  - 00_01_02_skill_registry
  - 00_01_09_action_registry
  - 00_01_10_contexto_e_container
  - 00_01_11_cli_models_e_formatter
  - 00_01_12_cli_router
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
  - src/py_sdd_toolkit/cli/__init__.py
fast_track: false
---

# Task 13: Bootstrap de Aplicação (`app/bootstrap.py`), Runner CLI (`cli/runner/`) e Entrypoint Mínimo (`main.py`)

## 1. Objetivo
Separar claramente o *composition root* em camadas coesas e extensíveis (OCP), mantendo `main.py` estritamente como entrypoint mínimo sem lógica de negócio, montagem de grafo ou tratamento de erro:

- **Bootstrap agnóstico de interface (`app/bootstrap.py`):** implementar `SharedContextFactory.create(...)` instanciando `AppConfig`, `ActionRegistry`, `SkillRegistry` e `SharedContext` novos por invocação (sem estado global mutável), pronto para ser reutilizado por `cli/` e futuras interfaces (`api/`, `workers/`).
- **Subpacote de execução e erro de borda (`cli/runner/`):**
  - `CliBootstrapErrorHandler`: captura e traduz exceções inesperadas de bootstrap/despacho em `exit_code = 3` (`INTERNAL_ERROR`), escrevendo o traceback técnico exclusivamente em `io.stderr` e emitindo envelope JSON válido em `io.stdout` (modos agente/`--json`) ou saída formatada via `HumanResultFormatter` em `io.stderr` (modo humano textual).
  - `CliRunner`: executa uma invocação completa da CLI compondo `mode`, `router_factory`, `io_factory`, `error_handler` e `force_json_errors`, eliminando qualquer duplicação entre modos.
  - `CliRunnerFactory`: mantém um registry imutável `Mapping[CliMode, CliModeSpec]` (Open/Closed para novos modos CLI), conectando `SharedContextFactory` + `CliRouterFactory` + `CliBootstrapErrorHandler` e configurando os streams de cada modo (`HUMAN`: `stdout=sys.stdout, stderr=sys.stderr` com `NullStdin` padrão; `AGENT`: `stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr`).
- **Entrypoint mínimo (`main.py`):** expor exclusivamente as duas funções de 1 linha declaradas em `[project.scripts]` no `pyproject.toml` (`main` para `sdd` e `main_agent` para `sdd_agent`) delegando para `CliRunnerFactory().create(mode)(argv)`.

## 2. Dependências Prévias
- `00_01_02_skill_registry` (fornece `SkillRegistry`).
- `00_01_09_action_registry` (fornece `ActionRegistry` e `ActionInputValidator`).
- `00_01_10_contexto_e_container` (fornece `AppConfig` e `SharedContext`).
- `00_01_11_cli_models_e_formatter` (fornece `CliMode`, `ResultFormatterProtocol`, `JsonResultFormatter`, `HumanResultFormatter` e `resolve_exit_code`).
- `00_01_12_cli_router` (fornece `CliRouter`, `CliRouterFactory`, `CliIO`, `StreamWriterProtocol`, `StdoutWriter` e `StderrWriter`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:20-22` — `[project.scripts]` já declara `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `src/py_sdd_toolkit/app/error_handling/` — `ErrorCode`, `ExecutionError`, `BlockedActionError`, `InternalApplicationError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/results/factory.py` — `ExecutionResultFactory` (Task 06).
- `src/py_sdd_toolkit/app/registry/actions/` — `ActionRegistry`, `ActionInputValidator` (Task 09).
- `src/py_sdd_toolkit/app/context.py` e `src/py_sdd_toolkit/app/__init__.py` — `AppConfig`, `SharedContext` e fachada pública de `app/` (Task 10).
- `src/py_sdd_toolkit/cli/` — `CliMode`, `ResultFormatterProtocol`, `JsonResultFormatter`, `HumanResultFormatter`, `resolve_exit_code` (Task 11), `CliRouter`, `CliRouterFactory`, `CliIO`, `StreamWriterProtocol`, `StdoutWriter`, `StderrWriter` e fachada pública `cli/__init__.py` (Task 12).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/
├── app/
│   ├── __init__.py           # [A] Wiring: reexportar SharedContextFactory no __all__
│   └── bootstrap.py          # [C] SharedContextFactory (bootstrap agnóstico de interface)
├── cli/
│   ├── __init__.py           # [A] Wiring: reexportar fachada pública de cli/runner no __all__
│   └── runner/
│       ├── __init__.py       # [C] Fachada pública do subpacote (__all__)
│       ├── models.py         # [C] CliModeSpec (io_factory e force_json_errors por modo)
│       ├── io_factories.py   # [C] build_human_io, build_agent_io e DEFAULT_MODE_SPECS
│       ├── ports.py          # [C] CliRunnerProtocol e CliBootstrapErrorHandlerProtocol
│       ├── error_handler.py  # [C] CliBootstrapErrorHandler (__call__ -> _handle)
│       ├── runner.py         # [C] CliRunner (__call__ -> _run)
│       └── factory.py        # [C] CliRunnerFactory (registry imutável por CliMode)
└── main.py                   # [C] Entrypoint mínimo: main() (sdd) e main_agent() (sdd_agent)
```

Todos os arquivos de comportamento respeitam estritamente 1 classe por arquivo, protocolos decorados com `@abstractmethod` com herança explícita nas implementações concretas (`CliRunner` e `CliBootstrapErrorHandler`), `__call__` enxuto delegando apenas a métodos privados semânticos (`_run` / `_handle`), e isolamento rígido de fronteiras (`app/bootstrap.py` nunca importa `cli/`; `cli/runner/` nunca importa `services/`; `main.py` importa apenas `CliMode` e `CliRunnerFactory`).

## 5. Contratos e Snippets de Referência

### `app/bootstrap.py`
```python
from pathlib import Path

from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry


class SharedContextFactory:
    @staticmethod
    def create(
        *,
        project_root: Path | None = None,
        debug: bool = False,
    ) -> SharedContext:
        action_registry = ActionRegistry()
        skill_registry = SkillRegistry()
        return SharedContext(
            config=AppConfig(
                project_root=project_root or Path.cwd(),
                debug=debug,
            ),
            action_registry=action_registry,
            skill_registry=skill_registry,
        )
```

### `cli/runner/models.py` e `cli/runner/ports.py`
```python
from abc import abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Protocol

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO


@dataclass(frozen=True)
class CliModeSpec:
    io_factory: Callable[[], CliIO]
    force_json_errors: bool = False


class CliRunnerProtocol(Protocol):
    @abstractmethod
    def __call__(self, argv: Sequence[str] | None = None) -> int: ...


class CliBootstrapErrorHandlerProtocol(Protocol):
    @abstractmethod
    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int: ...
```

### `cli/runner/io_factories.py`
```python
import sys
from collections.abc import Mapping
from types import MappingProxyType

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router.streams.models import CliIO
from py_sdd_toolkit.cli.runner.models import CliModeSpec


def build_human_io() -> CliIO:
    return CliIO(stdout=sys.stdout, stderr=sys.stderr)


def build_agent_io() -> CliIO:
    return CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)


DEFAULT_MODE_SPECS: Mapping[CliMode, CliModeSpec] = MappingProxyType(
    {
        CliMode.HUMAN: CliModeSpec(io_factory=build_human_io, force_json_errors=False),
        CliMode.AGENT: CliModeSpec(io_factory=build_agent_io, force_json_errors=True),
    }
)
```

### `cli/runner/error_handler.py`
```python
import traceback

from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.cli.formatters import (
    HumanResultFormatter,
    JsonResultFormatter,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import (
    CliIO,
    StderrWriter,
    StdoutWriter,
    StreamWriterProtocol,
)
from py_sdd_toolkit.cli.runner.ports import CliBootstrapErrorHandlerProtocol
from py_sdd_toolkit.cli.utils import resolve_exit_code


class CliBootstrapErrorHandler(CliBootstrapErrorHandlerProtocol):
    def __init__(
        self,
        *,
        stdout_writer: StreamWriterProtocol | None = None,
        stderr_writer: StreamWriterProtocol | None = None,
        human_formatter: ResultFormatterProtocol | None = None,
    ) -> None:
        self._stdout_writer = stdout_writer or StdoutWriter()
        self._stderr_writer = stderr_writer or StderrWriter()
        self._human_formatter = human_formatter or HumanResultFormatter()

    def __call__(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        return self._handle(exc, mode=mode, as_json=as_json, io=io)

    def _handle(
        self,
        exc: Exception,
        *,
        mode: CliMode,
        as_json: bool,
        io: CliIO,
    ) -> int:
        traceback.print_exception(exc, file=io.stderr)
        result = ExecutionResultFactory.failed(
            action="bootstrap",
            error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
        )
        if as_json or mode == CliMode.AGENT:
            self._stdout_writer(JsonResultFormatter(mode=mode)(result), io=io)
        else:
            self._stderr_writer(self._human_formatter(result), io=io)
        return resolve_exit_code(result.status)  # 3
```

### `cli/runner/runner.py`
```python
import sys
from collections.abc import Callable, Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliIO, CliRouter
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)


class CliRunner(CliRunnerProtocol):
    def __init__(
        self,
        *,
        mode: CliMode,
        router_factory: Callable[[], CliRouter],
        io_factory: Callable[[], CliIO],
        error_handler: CliBootstrapErrorHandlerProtocol,
        force_json_errors: bool = False,
    ) -> None:
        self._mode = mode
        self._router_factory = router_factory
        self._io_factory = io_factory
        self._error_handler = error_handler
        self._force_json_errors = force_json_errors

    def __call__(self, argv: Sequence[str] | None = None) -> int:
        return self._run(argv)

    def _run(self, argv: Sequence[str] | None) -> int:
        args = self._resolve_argv(argv)
        as_json = self._resolve_as_json(args)
        io = self._io_factory()
        try:
            router = self._router_factory()
            return router.dispatch(self._mode, args, io=io)
        except Exception as exc:
            return self._error_handler(exc, mode=self._mode, as_json=as_json, io=io)

    def _resolve_argv(self, argv: Sequence[str] | None) -> list[str]:
        return list(sys.argv[1:] if argv is None else argv)

    def _resolve_as_json(self, args: Sequence[str]) -> bool:
        return self._force_json_errors or "--json" in args
```

### `cli/runner/factory.py`
```python
from collections.abc import Callable, Mapping
from types import MappingProxyType

from py_sdd_toolkit.app.bootstrap import SharedContextFactory
from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import (
    BlockedActionError,
    InternalApplicationError,
)
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliRouter, CliRouterFactory
from py_sdd_toolkit.cli.runner.error_handler import CliBootstrapErrorHandler
from py_sdd_toolkit.cli.runner.io_factories import DEFAULT_MODE_SPECS
from py_sdd_toolkit.cli.runner.models import CliModeSpec
from py_sdd_toolkit.cli.runner.ports import (
    CliBootstrapErrorHandlerProtocol,
    CliRunnerProtocol,
)
from py_sdd_toolkit.cli.runner.runner import CliRunner


class CliRunnerFactory:
    def __init__(
        self,
        *,
        mode_specs: Mapping[CliMode, CliModeSpec] | None = None,
        context_factory: Callable[[], SharedContext] | None = None,
        router_factory: Callable[[], CliRouter] | None = None,
        error_handler: CliBootstrapErrorHandlerProtocol | None = None,
    ) -> None:
        self._mode_specs: Mapping[CliMode, CliModeSpec] = MappingProxyType(
            dict(DEFAULT_MODE_SPECS if mode_specs is None else mode_specs)
        )
        self._context_factory = context_factory or SharedContextFactory.create
        self._router_factory = router_factory or self._build_default_router
        self._error_handler = error_handler or CliBootstrapErrorHandler()

    def create(self, mode: CliMode) -> CliRunnerProtocol:
        spec = self._mode_specs.get(mode)
        if spec is None:
            raise BlockedActionError(
                code=ErrorCode.INVALID_ARGUMENT,
                message=f"Modo CLI não suportado: {mode.value}.",
            )
        return CliRunner(
            mode=mode,
            router_factory=self._router_factory,
            io_factory=spec.io_factory,
            error_handler=self._error_handler,
            force_json_errors=spec.force_json_errors,
        )

    def _build_default_router(self) -> CliRouter:
        context = self._context_factory()
        if context.action_registry is None:
            raise InternalApplicationError(
                message="SharedContext requer ActionRegistry configurado.",
            )
        return CliRouterFactory.create(
            context=context,
            action_registry=context.action_registry,
            input_validator=ActionInputValidator(),
        )
```

### `main.py`
```python
from collections.abc import Sequence

from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.runner import CliRunnerFactory


def main(argv: Sequence[str] | None = None) -> int:
    return CliRunnerFactory().create(CliMode.HUMAN)(argv)


def main_agent(argv: Sequence[str] | None = None) -> int:
    return CliRunnerFactory().create(CliMode.AGENT)(argv)
```

## 6. Critérios Objetivos de Conclusão
1. `SharedContextFactory.create(project_root=..., debug=...)` (`app/bootstrap.py`) instancia novos `AppConfig`, `ActionRegistry`, `SkillRegistry` e `SharedContext` por chamada, sem compartilhar estado global mutável e sem importar `cli/`.
2. `CliBootstrapErrorHandler` (`cli/runner/error_handler.py`) herda explicitamente de `CliBootstrapErrorHandlerProtocol`, delega `__call__` para `_handle`, imprime o traceback técnico apenas em `io.stderr`, retorna `exit_code = 3` (`INTERNAL_ERROR`, `command == "bootstrap"`), emite envelope JSON válido em `io.stdout` nos modos agente/`--json` e erro formatado via `HumanResultFormatter` em `io.stderr` no modo humano textual (sem poluir `io.stdout`).
3. `CliRunner` (`cli/runner/runner.py`) herda explicitamente de `CliRunnerProtocol`, delega `__call__` para `_run`, resolve `sys.argv[1:]` quando `argv is None`, instancia `io` e `router` limpos por chamada, despacha `router.dispatch(mode, args, io=io)` e delega exceções inesperadas (do bootstrap ou despacho) ao `error_handler`.
4. `CliRunnerFactory` (`cli/runner/factory.py`) opera via registry imutável `Mapping[CliMode, CliModeSpec]` (suportando extensão/injeção sem `if/elif` por modo, rejeitando modo não registrado com `BlockedActionError(INVALID_ARGUMENT)`), conecta `HUMAN` com `CliIO(stdout=sys.stdout, stderr=sys.stderr)` (`NullStdin` padrão) e `AGENT` com `CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)`, e falha explicitamente com `InternalApplicationError` se um `context_factory` customizado omitir `action_registry`.
5. `main.py` contém exclusivamente os entrypoints mínimos `main(argv=None)` (`CliMode.HUMAN`) e `main_agent(argv=None)` (`CliMode.AGENT`) delegando para `CliRunnerFactory`, sem `try/except`, sem construção manual de router e sem importar `app/` ou `services/`.
6. Fachadas `app/__init__.py`, `cli/runner/__init__.py` e `cli/__init__.py` reexportam todos os novos símbolos públicos via `__all__`, e a suíte cobre de 5 a 10 testes unitários/contrato/arquitetura em `tests/test_main.py` com `ruff` e `mypy --strict` limpos.
