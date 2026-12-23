---
approved: false
implemented: false
task_type: task
spec_version: 7
depends_on:
  - 02_skill_registry
  - 09_action_registry
  - 10_contexto_e_container
  - 11_cli_models_e_formatter
  - 12_cli_router
allowed_wiring_files: []
fast_track: false
---

# Task 13: Composition Root e Entrypoints CLI (`main.py`)

## 1. Objetivo
Implementar o *composition root* em `src/py_sdd_toolkit/main.py` responsável por:

- Instanciar todas as dependências da aplicação por invocação (`AppConfig`, `SharedContext`, `ActionRegistry`, `SkillRegistry`, `ActionInputValidator` e `CliRouter` via `CliRouterFactory.create(...)`) em `build_router()`, sem estado global mutável.
- Expor os entrypoints `main` (`sdd`) e `main_agent` (`sdd_agent`) já declarados em `[project.scripts]` no `pyproject.toml`, conectando explicitamente os streams do processo via `CliIO` (`main`: `stdout=sys.stdout, stderr=sys.stderr` mantendo `stdin=NullStdin()`; `main_agent`: `stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr`) e delegando para `router.dispatch(CliMode.HUMAN, ...)` e `router.dispatch(CliMode.AGENT, ...)`.
- Capturar erros inesperados durante o bootstrap ou despacho e convertê-los em `exit_code = 3` (`INTERNAL_ERROR`), emitindo envelope JSON válido em `stdout` nos modos agente/`--json` e escrevendo o traceback técnico exclusivamente em `stderr`.

## 2. Dependências Prévias
- `02_skill_registry` (fornece `SkillRegistry`).
- `09_action_registry` (fornece `ActionRegistry` e `ActionInputValidator`).
- `10_contexto_e_container` (fornece `AppConfig` e `SharedContext`).
- `11_cli_models_e_formatter` (fornece `CliMode`, `JsonResultFormatter` e `resolve_exit_code`).
- `12_cli_router` (fornece `CliRouter`, `CliRouterFactory` e `CliIO`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:20-22` — `[project.scripts]` já declara `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `src/py_sdd_toolkit/app/error_handling/` — `ErrorCode`, `ExecutionError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/results/` — `ExecutionResult`, `ExecutionResultFactory` (Tasks 05–06).
- `src/py_sdd_toolkit/app/registry/actions/` — `ActionRegistry`, `ActionInputValidator` (Task 09).
- `src/py_sdd_toolkit/app/context.py` — `AppConfig`, `SharedContext` (Task 10).
- `src/py_sdd_toolkit/cli/` — `CliMode`, `JsonResultFormatter`, `resolve_exit_code` (Task 11), `CliRouter`, `CliRouterFactory` e `CliIO` (Task 12).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/
└── main.py  # [C] Composition root: build_router(), main() (sdd),
             #     main_agent() (sdd_agent) e tratamento de erro de bootstrap
```

Cada chamada a `main()` ou `main_agent()` constrói um grafo novo de dependências via `build_router()` (sem singletons globais), injeta os streams do processo explicitamente via `CliIO`, repassa `(mode, argv, io=...)` ao `CliRouter.dispatch(...)` e garante a segregação estrita `stdout` vs. `stderr` mesmo em exceções inesperadas.

## 5. Contratos e Snippets de Referência

### `main.py`
```python
from collections.abc import Sequence
from pathlib import Path
import sys
import traceback
from typing import Any, TextIO

from py_sdd_toolkit.app.context import AppConfig, SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.registry.skills.registry import SkillRegistry
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.cli.formatters import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliIO, CliRouter, CliRouterFactory
from py_sdd_toolkit.cli.utils import resolve_exit_code


def build_router(project_root: Path | None = None) -> CliRouter:
    action_registry = ActionRegistry()
    skill_registry = SkillRegistry()
    context = SharedContext(
        config=AppConfig(project_root=project_root or Path.cwd()),
        action_registry=action_registry,
        skill_registry=skill_registry,
    )
    return CliRouterFactory.create(
        context=context,
        action_registry=action_registry,
        input_validator=ActionInputValidator(),
    )


def _handle_bootstrap_error(
    exc: Exception,
    *,
    mode: CliMode,
    as_json: bool,
    stdout: TextIO,
    stderr: TextIO,
) -> int:
    traceback.print_exc(file=stderr)
    result: ExecutionResult[Any] = ExecutionResultFactory.failed(
        action="bootstrap",
        error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
    )
    if as_json or mode == CliMode.AGENT:
        stdout.write(JsonResultFormatter(mode=mode)(result) + "\n")
    else:
        stderr.write(f"Erro interno: {exc}\n")
    return resolve_exit_code(result.status)  # 3


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    try:
        router = build_router()
        io = CliIO(stdout=sys.stdout, stderr=sys.stderr)
        return router.dispatch(CliMode.HUMAN, args, io=io)
    except Exception as exc:
        return _handle_bootstrap_error(
            exc,
            mode=CliMode.HUMAN,
            as_json=as_json,
            stdout=sys.stdout,
            stderr=sys.stderr,
        )


def main_agent(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        router = build_router()
        io = CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
        return router.dispatch(CliMode.AGENT, args, io=io)
    except Exception as exc:
        return _handle_bootstrap_error(
            exc,
            mode=CliMode.AGENT,
            as_json=True,
            stdout=sys.stdout,
            stderr=sys.stderr,
        )
```

## 6. Critérios Objetivos de Conclusão
1. `build_router(project_root=...)` instancia novos `ActionRegistry`, `SkillRegistry`, `SharedContext` e `CliRouter` (via `CliRouterFactory.create(...)`) por chamada, sem compartilhar estado global mutável entre invocações.
2. `main(argv)` monta `CliIO(stdout=sys.stdout, stderr=sys.stderr)` (mantendo `NullStdin` padrão), delega para `router.dispatch(CliMode.HUMAN, args, io=io)` e retorna seu `exit_code`.
3. `main_agent(argv)` monta `CliIO(stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)`, delega para `router.dispatch(CliMode.AGENT, args, io=io)` e retorna seu `exit_code`.
4. Exceções inesperadas no bootstrap/despacho de `main_agent()` ou `main(["--json", ...])` retornam `exit_code = 3`, escrevem exclusivamente um envelope JSON válido (`status == "error"`, `error.code == "INTERNAL_ERROR"`) em `stdout` e enviam o traceback apenas para `stderr`.
5. Exceções inesperadas em `main()` sem `--json` retornam `exit_code = 3`, não poluem `stdout` e escrevem traceback + mensagem de erro em `stderr`.
6. Cobertura de 5 a 10 testes unitários em `tests/test_main.py` com `ruff` e `mypy --strict` limpos.
