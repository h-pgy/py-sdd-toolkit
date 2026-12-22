---
approved: false
implemented: false
task_type: task
spec_version: 6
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
- `11_cli_models_e_formatter` (fornece `CliMode`, `STATUS_TO_EXIT_CODE`, `cli/utils/`, `cli/formatters/` e `cli/parser/`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:19-21` — `[project.scripts]` já declara `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `src/py_sdd_toolkit/app/error_handling/` — `ApplicationError`, `BlockedActionError`, `ErrorCode`, `ExecutionError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills/registry.py` — `SkillRegistry` (Task 02).
- `src/py_sdd_toolkit/app/registry/actions/registry.py` e `input_validator.py` — `ActionRegistry` (`get`, `input_schema`) e `ActionInputValidator` (Task 09).
- `src/py_sdd_toolkit/app/context.py` — `AppConfig`, `SharedContext` (Task 10).
- `src/py_sdd_toolkit/cli/models.py`, `src/py_sdd_toolkit/cli/utils/`, `src/py_sdd_toolkit/cli/formatters/` e `src/py_sdd_toolkit/cli/parser/` — modelos, utilitários (`resolve_exit_code`, `params_to_cli_flags`, `serialize_json`), formatadores (`JsonResultFormatter`, `HumanResultFormatter`) e bindings por protocolo (Task 11).

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/
├── main.py          # [C] Composition root: build_router(), main() (sdd)
│                    #     e main_agent() (sdd_agent)
└── cli/
    ├── __init__.py  # [A] Wiring: reexportar CliRouter no __all__
    └── router.py    # [C] CliRouter: dispatch_human() (com --json) e
                     #     dispatch_agent() (JSON + --schema)
```

`CliRouter` executa o mesmo pipeline simétrico via `CliCommandBindingProtocol` nos dois modos (`binding.parse_args(...) -> ActionInputValidator -> orchestrator.execute(...) -> binding.render(result)`), sem prompts interativos no modo agente; `main.py` instancia todas as dependências por invocação sem estado global mutável e trata erros de bootstrap com `exit_code = 3` (JSON válido em `stdout` em modo agente/JSON e traceback apenas em `stderr`).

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
from py_sdd_toolkit.cli.formatters import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.parser import (
    CliAgentCommandBinding,
    CliCommandBindingProtocol,
    CliHumanCommandBinding,
)
from py_sdd_toolkit.cli.utils import resolve_exit_code


class CliRouter:
    def __init__(
        self,
        *,
        context: SharedContext,
        action_registry: ActionRegistry,
        input_validator: ActionInputValidator | None = None,
        human_bindings: Mapping[str, CliCommandBindingProtocol[Sequence[str]]] | None = None,
        agent_bindings: Mapping[str, CliCommandBindingProtocol[str]] | None = None,
    ) -> None:
        self._context = context
        self._action_registry = action_registry
        self._input_validator = input_validator or ActionInputValidator()
        self._human_bindings = dict(human_bindings or {})
        self._agent_bindings = dict(agent_bindings or {})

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
            binding = self._agent_bindings.get(action) or CliAgentCommandBinding(action=action)
            parsed_payload = binding.parse_args(raw_payload)
            input_dto = self._input_validator(descriptor, parsed_payload)
            orchestrator = descriptor.orchestrator_factory(self._context)
            result = orchestrator.execute(input_dto)
            out.write(binding.render(result) + "\n")
            return resolve_exit_code(result.status)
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
            binding = self._human_bindings.get(action) or CliHumanCommandBinding(action=action)
            parsed_payload = binding.parse_args(clean_argv[1:])
            input_dto = self._input_validator(descriptor, parsed_payload)
            orchestrator = descriptor.orchestrator_factory(self._context)
            result = orchestrator.execute(input_dto)
            if use_json:
                return self._emit_json(result, CliMode.HUMAN, out)
            out.write(binding.render(result) + "\n")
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
from py_sdd_toolkit.cli.formatters import JsonResultFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.router import CliRouter
from py_sdd_toolkit.cli.utils import resolve_exit_code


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
        stdout.write(JsonResultFormatter(mode=mode)(result) + "\n")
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
4. `dispatch_human` suporta `--json` antes ou depois do subcomando produzindo o mesmo envelope JSON canônico, e ambos os modos usam bindings via `CliCommandBindingProtocol` (`CliHumanCommandBinding` / `CliAgentCommandBinding`) validando o payload contra o mesmo `InputDTO` da ação.
5. `main()` e `main_agent()` não mantêm estado global mutável entre chamadas e convertem erros inesperados de bootstrap em `exit_code = 3` (JSON válido em `stdout` no modo agente/JSON; traceback apenas em `stderr`).
6. Cobertura de 5 a 10 testes unitários em `tests/cli/` e `tests/test_main.py` com `ruff` e `mypy --strict` limpos.
