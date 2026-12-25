---
approved: true
implemented: true
task_type: task
spec_version: 6
depends_on:
  - 00_01_06_protocolo_e_execution_result
allowed_wiring_files: []
fast_track: false
---

# Task 11: Modelos (`cli/models.py`), Utilitários (`cli/utils/`), Formatadores (`cli/formatters/`) e Bindings (`cli/parser/`)

## 1. Objetivo
Implementar os contratos da camada de borda `cli/` com separação estrita de responsabilidades para desacoplar apresentação, parsing de entrada e protocolo de saída da camada `app/`: `CliMode` e `STATUS_TO_EXIT_CODE` (`cli/models.py`), o subpacote de utilitários puros (`cli/utils/`: `resolve_exit_code`, `params_to_cli_flags` e `serialize_json`), o subpacote de formatadores (`cli/formatters/`: `SCHEMA_VERSION`, `ResultFormatterProtocol`, `FormattedNextAction`, `JsonEnvelope`, `NextActionFormatter`, `JsonResultFormatter` e `HumanResultFormatter`) e o subpacote de bindings por modo (`cli/parser/`: `CliCommandBindingProtocol`, `CliHumanCommandBinding` e `CliAgentCommandBinding`).

## 2. Dependências Prévias
- `00_01_06_protocolo_e_execution_result` (fornece `ResultProtocol`, `ExecutionResult`, `ResultStatus`, `NextAction`, `SkillDescriptor`, `StateSnapshot`, `WorkflowContext`, `ExecutionError`, `WarningItem`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/results/` — `ResultProtocol`, `ResultStatus`, `NextAction`, `WarningItem` (Tasks 01, 05–06).
- `src/py_sdd_toolkit/app/state/models/` — `WorkflowContext`, `StateSnapshot` (Task 03).
- `src/py_sdd_toolkit/app/error_handling/models.py` — `ExecutionError` (Task 01).
- `docs/references/architecture_standard/README.md:69-75` — `cli/` importa apenas `app/` (nunca `services/`).
- `docs/references/testing.md:51-53` — testes de contrato de `cli/` validando mapeamento de exit codes e envelope JSON.

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/cli/
├── __init__.py         # [C] Fachada pública do pacote cli (__all__)
├── models.py           # [C] CliMode (StrEnum) e STATUS_TO_EXIT_CODE
│                       #     (MappingProxyType)
├── utils/
│   ├── __init__.py     # [C] Fachada do subpacote cli.utils (__all__)
│   ├── exit_code.py    # [C] resolve_exit_code(status: ResultStatus) -> int
│   ├── flags.py        # [C] params_to_cli_flags (Mapping -> flags CLI com
│   │                   #     ordenação determinística e shlex.quote)
│   └── json.py         # [C] serialize_json (BaseModel -> JSON UTF-8)
├── formatters/
│   ├── __init__.py     # [C] Fachada do subpacote cli.formatters (__all__)
│   ├── models.py       # [C] SCHEMA_VERSION, ResultFormatterProtocol,
│   │                   #     FormattedNextAction e JsonEnvelope
│   ├── next_action.py  # [C] NextActionFormatter (NextAction + CliMode
│   │                   #     -> FormattedNextAction, usa params_to_cli_flags)
│   ├── json.py         # [C] JsonResultFormatter (compõe NextActionFormatter
│   │                   #     e resolve_exit_code -> envelope ACI)
│   └── human.py        # [C] HumanResultFormatter (compõe NextActionFormatter
│                       #     -> saída textual legível)
└── parser/
    ├── __init__.py     # [C] Fachada do subpacote cli.parser (__all__)
    ├── models.py       # [C] CliCommandBindingProtocol[TInput_contra]
    ├── human.py        # [C] _default_parse_human_args e
    │                   #     CliHumanCommandBinding (render: HumanResultFormatter)
    └── agent.py        # [C] _default_parse_agent_args, _default_agent_renderer
                        #     e CliAgentCommandBinding (render: JsonResultFormatter)
```

Todos os arquivos da task são novos (`[C]`), organizados por responsabilidade única sem imports circulares (`cli/models.py` -> `cli/utils/` -> `cli/formatters/` -> `cli/parser/`), consumindo exclusivamente contratos públicos de `app/` (nunca `services/`).

## 5. Contratos e Snippets de Referência

### `cli/models.py`
```python
from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType

from py_sdd_toolkit.app.results.status import ResultStatus


class CliMode(StrEnum):
    HUMAN = "human"
    AGENT = "agent"


STATUS_TO_EXIT_CODE: Mapping[ResultStatus, int] = MappingProxyType(
    {
        ResultStatus.OK: 0,
        ResultStatus.BLOCKED: 1,
        ResultStatus.CORRUPTED: 2,
        ResultStatus.ERROR: 3,
    }
)
```

### `cli/utils/exit_code.py`
```python
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.models import STATUS_TO_EXIT_CODE


def resolve_exit_code(status: ResultStatus) -> int:
    return STATUS_TO_EXIT_CODE[status]
```

### `cli/utils/flags.py`
```python
from collections.abc import Mapping, Sequence
import shlex
from typing import Any


def params_to_cli_flags(params: Mapping[str, Any]) -> str:
    tokens: list[str] = []
    for key in sorted(params):
        value = params[key]
        flag = f"--{key.replace('_', '-')}"
        if value is None or value is False:
            continue
        if value is True:
            tokens.append(flag)
        elif isinstance(value, Sequence) and not isinstance(value, str | bytes):
            for item in value:
                tokens.extend((flag, shlex.quote(str(item))))
        else:
            tokens.extend((flag, shlex.quote(str(value))))
    return " ".join(tokens)
```

### `cli/utils/json.py`
```python
import json
from typing import Any

from pydantic import BaseModel


def serialize_json(value: Any, *, sort_keys: bool = False) -> str:
    payload = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
    return json.dumps(payload, ensure_ascii=False, sort_keys=sort_keys)
```

### `cli/utils/__init__.py`
```python
from py_sdd_toolkit.cli.utils.exit_code import resolve_exit_code
from py_sdd_toolkit.cli.utils.flags import params_to_cli_flags
from py_sdd_toolkit.cli.utils.json import serialize_json

__all__ = [
    "params_to_cli_flags",
    "resolve_exit_code",
    "serialize_json",
]
```

### `cli/formatters/models.py`
```python
from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict

from py_sdd_toolkit.app.error_handling.models import ExecutionError
from py_sdd_toolkit.app.results.models.warning import WarningItem
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.state.models.context import WorkflowContext
from py_sdd_toolkit.app.state.models.snapshot import StateSnapshot

SCHEMA_VERSION = "1.0"


class ResultFormatterProtocol(Protocol):
    def __call__(self, result: ResultProtocol[Any]) -> str: ...


class FormattedNextAction(BaseModel):
    model_config = ConfigDict(frozen=True)

    actor: str
    command: str
    skill: str | None = None


class JsonEnvelope(BaseModel):
    model_config = ConfigDict(frozen=True)

    schema_version: str = SCHEMA_VERSION
    status: str
    exit_code: int
    command: str
    context: WorkflowContext
    state: StateSnapshot
    data: Any = None
    warnings: tuple[WarningItem, ...] = ()
    error: ExecutionError | None = None
    next_action: FormattedNextAction | None = None
```

### `cli/formatters/next_action.py`
```python
from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import params_to_cli_flags, serialize_json


class NextActionFormatter:
    def __call__(self, next_action: NextAction, mode: CliMode) -> FormattedNextAction:
        return FormattedNextAction(
            actor=next_action.actor.value,
            command=self._format_command(next_action, mode),
            skill=next_action.skill.name if next_action.skill is not None else None,
        )

    def _format_command(self, next_action: NextAction, mode: CliMode) -> str:
        if next_action.is_external:
            return next_action.action
        if mode == CliMode.AGENT:
            return self._format_agent_command(next_action)
        return self._format_human_command(next_action)

    def _format_agent_command(self, next_action: NextAction) -> str:
        if not next_action.params:
            return f"sdd_agent {next_action.action}"
        payload = serialize_json(dict(next_action.params), sort_keys=True)
        return f"sdd_agent {next_action.action} --input '{payload}'"

    def _format_human_command(self, next_action: NextAction) -> str:
        flags = params_to_cli_flags(next_action.params)
        return f"sdd {next_action.action} {flags}".strip()
```

### `cli/formatters/json.py`
```python
from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.models import FormattedNextAction, JsonEnvelope
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import resolve_exit_code, serialize_json


class JsonResultFormatter:
    def __init__(
        self,
        *,
        mode: CliMode,
        next_action_formatter: NextActionFormatter | None = None,
    ) -> None:
        self._mode = mode
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    def solve_next_action(self, result: ResultProtocol[Any]) -> FormattedNextAction | None:
        if result.next_action is None:
            return None
        return self._next_action_formatter(result.next_action, self._mode)

    def build_envelope(self, result: ResultProtocol[Any]) -> JsonEnvelope:
        return JsonEnvelope(
            status=result.status.value,
            exit_code=resolve_exit_code(result.status),
            command=result.action,
            context=result.context,
            state=result.state,
            data=result.data,
            warnings=result.warnings,
            error=result.error,
            next_action=self.solve_next_action(result),
        )

    def __call__(self, result: ResultProtocol[Any]) -> str:
        return serialize_json(self.build_envelope(result))
```

### `cli/formatters/human.py`
```python
from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter
from py_sdd_toolkit.cli.models import CliMode
from py_sdd_toolkit.cli.utils import serialize_json


class HumanResultFormatter:
    def __init__(self, *, next_action_formatter: NextActionFormatter | None = None) -> None:
        self._next_action_formatter = next_action_formatter or NextActionFormatter()

    def __call__(self, result: ResultProtocol[Any]) -> str:
        sections = [
            self._format_header(result),
            self._format_data(result),
            self._format_warnings(result),
            self._format_error(result),
            self._format_next_action(result),
        ]
        return "\n".join(section for section in sections if section)

    def _format_header(self, result: ResultProtocol[Any]) -> str:
        return f"[{result.status.value.upper()}] {result.action}"

    def _format_data(self, result: ResultProtocol[Any]) -> str:
        if result.data is None:
            return ""
        return f"Dados: {serialize_json(result.data)}"

    def _format_warnings(self, result: ResultProtocol[Any]) -> str:
        if not result.has_warnings:
            return ""
        lines = ["Avisos:"]
        for warning in result.warnings:
            target = f" ({warning.target})" if warning.target else ""
            lines.append(f"  - [{warning.code}]{target}: {warning.message}")
        return "\n".join(lines)

    def _format_error(self, result: ResultProtocol[Any]) -> str:
        if result.error is None:
            return ""
        lines = [f"Erro [{result.error.code.value}]: {result.error.message}"]
        for violation in result.error.violations:
            lines.append(f"  - {violation.rule} ({violation.target}): {violation.detail}")
        return "\n".join(lines)

    def _format_next_action(self, result: ResultProtocol[Any]) -> str:
        if result.next_action is None:
            return ""
        formatted = self._next_action_formatter(result.next_action, CliMode.HUMAN)
        skill_suffix = f" [skill: {formatted.skill}]" if formatted.skill else ""
        return f"Próxima ação ({formatted.actor}): {formatted.command}{skill_suffix}"
```

### `cli/formatters/__init__.py`
```python
from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import (
    SCHEMA_VERSION,
    FormattedNextAction,
    JsonEnvelope,
    ResultFormatterProtocol,
)
from py_sdd_toolkit.cli.formatters.next_action import NextActionFormatter

__all__ = [
    "SCHEMA_VERSION",
    "FormattedNextAction",
    "HumanResultFormatter",
    "JsonEnvelope",
    "JsonResultFormatter",
    "NextActionFormatter",
    "ResultFormatterProtocol",
]
```

### `cli/parser/models.py`
```python
from collections.abc import Callable, Mapping
from typing import Any, Protocol, TypeVar

from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol

TInput_contra = TypeVar("TInput_contra", contravariant=True)


class CliCommandBindingProtocol(Protocol[TInput_contra]):
    @property
    def action(self) -> str: ...

    @property
    def parse_args(self) -> Callable[[TInput_contra], str | Mapping[str, Any]]: ...

    @property
    def render(self) -> ResultFormatterProtocol: ...
```

### `cli/parser/human.py`
```python
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from py_sdd_toolkit.cli.formatters.human import HumanResultFormatter
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol


def _default_parse_human_args(_args: Sequence[str]) -> Mapping[str, Any]:
    return {}


@dataclass(frozen=True)
class CliHumanCommandBinding:
    action: str
    parse_args: Callable[[Sequence[str]], Mapping[str, Any]] = _default_parse_human_args
    render: ResultFormatterProtocol = field(default_factory=HumanResultFormatter)
```

### `cli/parser/agent.py`
```python
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from py_sdd_toolkit.cli.formatters.json import JsonResultFormatter
from py_sdd_toolkit.cli.formatters.models import ResultFormatterProtocol
from py_sdd_toolkit.cli.models import CliMode


def _default_parse_agent_args(raw_payload: str) -> str | Mapping[str, Any]:
    return raw_payload


def _default_agent_renderer() -> ResultFormatterProtocol:
    return JsonResultFormatter(mode=CliMode.AGENT)


@dataclass(frozen=True)
class CliAgentCommandBinding:
    action: str
    parse_args: Callable[[str], str | Mapping[str, Any]] = _default_parse_agent_args
    render: ResultFormatterProtocol = field(default_factory=_default_agent_renderer)
```

### `cli/parser/__init__.py`
```python
from py_sdd_toolkit.cli.parser.agent import CliAgentCommandBinding
from py_sdd_toolkit.cli.parser.human import CliHumanCommandBinding
from py_sdd_toolkit.cli.parser.models import CliCommandBindingProtocol

__all__ = [
    "CliAgentCommandBinding",
    "CliCommandBindingProtocol",
    "CliHumanCommandBinding",
]
```

## 6. Critérios Objetivos de Conclusão
1. `STATUS_TO_EXIT_CODE` (`cli/models.py`) e `resolve_exit_code` (`cli/utils/exit_code.py`) mapeiam deterministicamente (e de forma imutável) `OK -> 0`, `BLOCKED -> 1`, `CORRUPTED -> 2` e `ERROR -> 3`; `params_to_cli_flags` (`cli/utils/flags.py`) converte `Mapping` em flags CLI ordenadas com `shlex.quote` (omitindo `None`/`False`, convertendo `True` em flag booleana e repetindo sequências) e `serialize_json` (`cli/utils/json.py`) normaliza `BaseModel` e serializa JSON UTF-8.
2. `JsonResultFormatter` (`cli/formatters/json.py`) constrói `JsonEnvelope` com exatamente as 10 chaves fixas de primeiro nível (`schema_version == "1.0"`) e serializa JSON UTF-8 válido parseável por `json.loads()`.
3. `NextActionFormatter` (`cli/formatters/next_action.py`) adapta `command` conforme o modo (`sdd <action> ...` em humano via `params_to_cli_flags`, `sdd_agent <action> --input '...'` em agente, comando literal quando `is_external=True`) e serializa `skill` como `next_action.skill.name` ou `None`.
4. `HumanResultFormatter` (`cli/formatters/human.py`) renderiza de forma legível cabeçalho, dados, warnings, erros/violações e próximo passo sugerido compondo `NextActionFormatter`.
5. `CliHumanCommandBinding` (`cli/parser/human.py`) e `CliAgentCommandBinding` (`cli/parser/agent.py`) satisfazem `CliCommandBindingProtocol` (`cli/parser/models.py`), são reexportados em `cli/parser/__init__.py` (`__all__`), operam com seus defaults locais (`parse_args` retornando `{}` no humano e identidade/pass-through no agente; `render` via `HumanResultFormatter` e `JsonResultFormatter(mode=CliMode.AGENT)`) e aceitam callables customizados para extensão.
6. `cli/models.py`, `cli/utils/`, `cli/formatters/` e `cli/parser/` consomem apenas `ResultProtocol` / contratos públicos de `app/` (sem importar `services/`), com cobertura de 5 a 10 testes unitários em `tests/cli/` e `ruff` + `mypy --strict` limpos.
