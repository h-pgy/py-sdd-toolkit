---
approved: false
implemented: false
task_type: task
spec_version: 5
depends_on:
  - 09_action_registry
  - 10_contexto_e_container
  - 11_cli_models_e_formatter
allowed_wiring_files:
  - src/py_sdd_toolkit/cli/__init__.py
fast_track: false
---

# Task 12: Roteador CLI Dual (`CliRouter`) e Composition Root (`main.py`)

## 1. Objetivo
Implementar `CliRouter` (`cli/router.py`) para o despacho dual `sdd` (humano + flag global `--json`) e `sdd_agent` (JSON em `--input`/`stdin`/`{}`, consulta de JSON Schema por ação e execução estritamente não-bloqueante), além do composition root `main.py` expondo os entrypoints `main` (`sdd`) e `main_agent` (`sdd_agent`) declarados em `pyproject.toml`.

## 2. Dependências Prévias
- `09_action_registry` (fornece `ActionRegistry`, `ActionInputValidator` e `ActionDescriptor`).
- `10_contexto_e_container` (fornece `AppConfig` e `SharedContext` completo).
- `11_cli_models_e_formatter` (fornece `CliMode`, `CliCommandBinding`, `SCHEMA_VERSION`, `STATUS_TO_EXIT_CODE` e `cli/formatter.py`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:19-21` — `[project.scripts]` já declara `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `src/py_sdd_toolkit/app/error_handling/` — `ApplicationError`, `BlockedActionError`, `ErrorCode`, `ExecutionError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/registry/actions/registry.py` e `input_validator.py` — `ActionRegistry` (`get`, `input_schema`) e `ActionInputValidator` (Task 09).
- `src/py_sdd_toolkit/app/context.py` — `AppConfig`, `SharedContext` (Task 10).
- `src/py_sdd_toolkit/cli/models.py` e `src/py_sdd_toolkit/cli/formatter.py` — modelos e formatação dual (Task 11).

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/cli/router.py` — `CliRouter` com:
    - `dispatch_agent(argv, stdin=..., stdout=..., stderr=...) -> int`: suporta `schema <action>` e `<action> --schema` (retornando envelope JSON com `data: {"action": ..., "json_schema": ...}`), lê JSON via `--input`, `stdin` não-TTY não vazio ou `{}`, resolve `descriptor = action_registry.get(action)`, valida via `ActionInputValidator(descriptor, raw_payload)`, executa o orquestrador via `orchestrator_factory(context)` e emite exclusivamente JSON válido no `stdout` (sem jamais invocar `input()`).
    - `dispatch_human(argv, stdout=..., stderr=...) -> int`: suporta flag global `--json` (antes ou depois do subcomando), resolve `descriptor = action_registry.get(action)`, delega parse de flags ao `CliCommandBinding` da ação (ou fallback sem argumentos), valida o payload contra o mesmo `InputDTO` via `ActionInputValidator(descriptor, raw_payload)` e formata a saída conforme modo humano ou `--json`.
  - `src/py_sdd_toolkit/main.py` — composition root expondo `main(argv: Sequence[str] | None = None) -> int` e `main_agent(argv: Sequence[str] | None = None) -> int`, instanciando `SharedContext`, `ActionRegistry`, `SkillRegistry` e `CliRouter` por invocação (sem estado global mutável) e capturando qualquer erro inesperado de bootstrap com `exit_code = 3`, envelope JSON válido em modo JSON/agente e rastreamento apenas em `stderr`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/cli/__init__.py` — reexportar `CliRouter`.

## 5. Contratos e Snippets de Referência

### `cli/router.py`
```python
from collections.abc import Mapping, Sequence
import sys
from typing import Any, TextIO

from py_sdd_toolkit.app.context import SharedContext
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import ApplicationError, BlockedActionError
from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.registry.actions.input_validator import ActionInputValidator
from py_sdd_toolkit.app.registry.actions.registry import ActionRegistry
from py_sdd_toolkit.app.results.execution import ExecutionResult
from py_sdd_toolkit.app.results.factory import ExecutionResultFactory
from py_sdd_toolkit.cli.formatter import format_human, format_json, resolve_exit_code
from py_sdd_toolkit.cli.models import CliCommandBinding, CliMode


class CliRouter:
    def __init__(
        self,
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
        bindings: Mapping[str, CliCommandBinding] | None = None,
    ) -> None:
        self._context = context
        self._action_registry = action_registry
        self._input_validator = input_validator or ActionInputValidator()
        self._bindings = dict(bindings or {})

    def dispatch_agent(
        self,
        argv: Sequence[str],
        *,
        stdin: TextIO | None = None,
        stdout: TextIO | None = None,
        stderr: TextIO | None = None,
    ) -> int:
        out = stdout or sys.stdout
        action = ""
        try:
            if len(argv) == 2 and (argv[0] == "schema" or argv[1] == "--schema"):
                target_action = argv[1] if argv[0] == "schema" else argv[0]
                schema = self._action_registry.input_schema(target_action)
                result: ExecutionResult[Any] = ExecutionResultFactory.ok(
                    action=f"schema:{target_action}",
                    data={"action": target_action, "json_schema": schema},
                )
                return self._emit_json(result, CliMode.AGENT, out)

            action, raw_payload = self._parse_agent_argv(argv, stdin or sys.stdin)
            descriptor = self._action_registry.get(action)
            input_dto = self._input_validator(descriptor, raw_payload)
            orchestrator = descriptor.orchestrator_factory(self._context)
            result = orchestrator.execute(input_dto)
            return self._emit_json(result, CliMode.AGENT, out)
        except ApplicationError as exc:
            return self._emit_app_error(action or "agent", exc, CliMode.AGENT, out)

    def dispatch_human(
        self,
        argv: Sequence[str],
        *,
        stdout: TextIO | None = None,
        stderr: TextIO | None = None,
    ) -> int:
        out = stdout or sys.stdout
        use_json, clean_argv = self._extract_json_flag(argv)
        action = clean_argv[0] if clean_argv else ""
        try:
            if not action:
                raise BlockedActionError(
                    code=ErrorCode.INVALID_ARGUMENT,
                    message="Subcomando obrigatório não informado.",
                )
            descriptor = self._action_registry.get(action)
            binding = self._bindings.get(action)
            raw_payload = (
                binding.parse_human_args(clean_argv[1:])
                if binding is not None and binding.parse_human_args is not None
                else {}
            )
            input_dto = self._input_validator(descriptor, raw_payload)
            orchestrator = descriptor.orchestrator_factory(self._context)
            result = orchestrator.execute(input_dto)
            if use_json:
                return self._emit_json(result, CliMode.HUMAN, out)
            out.write(format_human(result, binding) + "\n")
            return resolve_exit_code(result.status)
        except ApplicationError as exc:
            if use_json:
                return self._emit_app_error(action or "cli", exc, CliMode.HUMAN, out)
            ...

    def _extract_json_flag(self, argv: Sequence[str]) -> tuple[bool, list[str]]: ...
    def _parse_agent_argv(self, argv: Sequence[str], stdin: TextIO) -> tuple[str, str]: ...
    def _emit_json(self, result: ExecutionResult[Any], mode: CliMode, out: TextIO) -> int: ...
```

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
from py_sdd_toolkit.cli.formatter import format_json, resolve_exit_code
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliRouter


def build_router(project_root: Path | None = None) -> CliRouter:
    action_registry = ActionRegistry()
    skill_registry = SkillRegistry()
    context = SharedContext(
        config=AppConfig(project_root=project_root or Path.cwd()),
        action_registry=action_registry,
        skill_registry=skill_registry,
    )
    return CliRouter(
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
        stdout.write(format_json(result, mode) + "\n")
    else:
        stderr.write(f"Erro interno: {exc}\n")
    return resolve_exit_code(result.status)  # 3


def main(argv: Sequence[str] | None = None) -> int: ...
def main_agent(argv: Sequence[str] | None = None) -> int: ...
```

## 6. Critérios Objetivos de Conclusão
1. `sdd_agent schema <action>` e `sdd_agent <action> --schema` retornam `exit_code = 0` e envelope JSON com `status == "ok"` e `data == {"action": <action>, "json_schema": <schema>}`.
2. `dispatch_agent` lê payload de `--input`, de `stdin` não-TTY ou assume `{}` quando omitido, resolve o `ActionDescriptor` no `ActionRegistry`, valida via `ActionInputValidator`, executa o orquestrador e emite exclusivamente um único objeto JSON válido em `stdout`.
3. Erros de ação inexistente ou JSON/schema inválido em `dispatch_agent` retornam `exit_code = 1` (`BLOCKED`, `INVALID_ARGUMENT`) com envelope JSON válido em `stdout` e nunca bloqueiam em prompts interativos.
4. `dispatch_human` suporta `--json` antes ou depois do subcomando produzindo o mesmo envelope JSON canônico, e em modo humano usa `CliCommandBinding` validando o payload contra o mesmo `InputDTO` da ação.
5. `main()` e `main_agent()` não mantêm estado global mutável entre chamadas e convertem erros inesperados de bootstrap em `exit_code = 3` (JSON válido em `stdout` no modo agente/JSON; traceback apenas em `stderr`).
6. Cobertura de 5 a 10 testes unitários em `tests/cli/` e `tests/test_main.py` com `ruff` e `mypy --strict` limpos.
