---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 06_protocolo_e_execution_result
allowed_wiring_files: []
fast_track: false
---

# Task 11: Modelos de Borda CLI (`cli/models.py`) e Formatador Dual (`cli/formatter.py`)

## 1. Objetivo
Implementar os contratos da camada de borda `cli/` responsáveis por desacoplar apresentação e protocolo de saída da camada `app/`: `CliMode`, `CliCommandBinding`, as constantes `SCHEMA_VERSION = "1.0"` e `STATUS_TO_EXIT_CODE`, o envelope JSON ACI canônico de 10 chaves, a formatação de `next_action` por modo (humano, agente e externo) e a renderização legível em modo humano.

## 2. Dependências Prévias
- `06_protocolo_e_execution_result` (fornece `ResultProtocol`, `ExecutionResult`, `ResultStatus`, `NextAction`, `SkillDescriptor`, `StateSnapshot`, `WorkflowContext`, `ExecutionError`, `WarningItem`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/results/` — `ResultProtocol`, `ResultStatus`, `NextAction`, `WarningItem` (Tasks 01, 05–06).
- `src/py_sdd_toolkit/app/state/models/` — `WorkflowContext`, `StateSnapshot` (Task 03).
- `src/py_sdd_toolkit/app/error_handling/models.py` — `ExecutionError` (Task 01).
- `docs/references/architecture_standard/README.md:69-75` — `cli/` importa apenas `app/` (nunca `services/`).
- `docs/references/testing.md:51-53` — testes de contrato de `cli/` validando mapeamento de exit codes e envelope JSON.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/cli/__init__.py` — fachada do pacote `cli` (`__all__`).
  - `src/py_sdd_toolkit/cli/models.py` — `CliMode(StrEnum)` (`HUMAN`, `AGENT`) e `CliCommandBinding` (dataclass imutável vinculando `action` a `parse_human_args` e `render_human` opcionais).
  - `src/py_sdd_toolkit/cli/formatter.py` — `SCHEMA_VERSION = "1.0"`, `STATUS_TO_EXIT_CODE = {OK: 0, BLOCKED: 1, CORRUPTED: 2, ERROR: 3}`, formatação de envelope JSON ACI de 10 chaves (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`), formatação de `next_action` conforme `CliMode` (`sdd ...`, `sdd_agent ... --input '...'`, ou literal quando `is_external=True`, com `skill` sendo `next_action.skill.name` ou `None`) e renderização humana (`format_human` delegando para `binding.render_human` ou usando saída padrão legível).

## 5. Contratos e Snippets de Referência

### `cli/models.py`
```python
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from py_sdd_toolkit.app.results.protocol import ResultProtocol


class CliMode(StrEnum):
    HUMAN = "human"
    AGENT = "agent"


@dataclass(frozen=True)
class CliCommandBinding:
    action: str
    parse_human_args: Callable[[Sequence[str]], Mapping[str, Any]] | None = None
    render_human: Callable[[ResultProtocol[Any]], str] | None = None
```

### `cli/formatter.py`
```python
import json
from typing import Any

from pydantic import BaseModel

from py_sdd_toolkit.app.results.models.next_action import NextAction
from py_sdd_toolkit.app.results.protocol import ResultProtocol
from py_sdd_toolkit.app.results.status import ResultStatus
from py_sdd_toolkit.cli.models import CliCommandBinding, CliMode

SCHEMA_VERSION = "1.0"

STATUS_TO_EXIT_CODE: dict[ResultStatus, int] = {
    ResultStatus.OK: 0,
    ResultStatus.BLOCKED: 1,
    ResultStatus.CORRUPTED: 2,
    ResultStatus.ERROR: 3,
}


def resolve_exit_code(status: ResultStatus) -> int:
    return STATUS_TO_EXIT_CODE[status]


def format_next_action(next_action: NextAction, mode: CliMode) -> dict[str, Any]:
    if next_action.is_external:
        command = next_action.action
    elif mode == CliMode.AGENT:
        payload = json.dumps(dict(next_action.params), ensure_ascii=False, sort_keys=True)
        command = (
            f"sdd_agent {next_action.action} --input '{payload}'"
            if next_action.params
            else f"sdd_agent {next_action.action}"
        )
    else:
        flags = " ".join(f"--{k.replace('_', '-')} {v}" for k, v in next_action.params.items())
        command = f"sdd {next_action.action} {flags}".strip()

    return {
        "actor": next_action.actor.value,
        "command": command,
        "skill": next_action.skill.name if next_action.skill is not None else None,
    }


def build_json_envelope(result: ResultProtocol[Any], mode: CliMode) -> dict[str, Any]:
    data = result.data.model_dump(mode="json") if isinstance(result.data, BaseModel) else result.data
    return {
        "schema_version": SCHEMA_VERSION,
        "status": result.status.value,
        "exit_code": resolve_exit_code(result.status),
        "command": result.action,
        "context": result.context.model_dump(mode="json"),
        "state": result.state.model_dump(mode="json"),
        "data": data,
        "warnings": [w.model_dump(mode="json") for w in result.warnings],
        "error": result.error.model_dump(mode="json") if result.error is not None else None,
        "next_action": (
            format_next_action(result.next_action, mode)
            if result.next_action is not None
            else None
        ),
    }


def format_json(result: ResultProtocol[Any], mode: CliMode) -> str:
    return json.dumps(build_json_envelope(result, mode), ensure_ascii=False)


def format_human(
    result: ResultProtocol[Any],
    binding: CliCommandBinding | None = None,
) -> str:
    if binding is not None and binding.render_human is not None:
        return binding.render_human(result)
    # Fallback padrão legível: status, dados, warnings, erros/violações e next_action
    ...
```

## 6. Critérios Objetivos de Conclusão
1. `STATUS_TO_EXIT_CODE` mapeia deterministicamente `OK -> 0`, `BLOCKED -> 1`, `CORRUPTED -> 2` e `ERROR -> 3`.
2. O envelope JSON emitido por `cli/formatter.py` possui exatamente as 10 chaves fixas de primeiro nível com `schema_version == "1.0"` e é sempre JSON válido parseável por `json.loads()`.
3. `next_action` no JSON adapta `command` conforme o modo (`sdd <action> ...` em humano, `sdd_agent <action> --input '...'` em agente, comando literal quando `is_external=True`) e serializa `skill` como `next_action.skill.name` ou `null`.
4. `format_human` utiliza `binding.render_human` quando definido e, caso contrário, renderiza de forma legível status, dados, warnings, erros/violações e próximo passo sugerido.
5. `cli/models.py` e `cli/formatter.py` consomem apenas `ResultProtocol` / contratos públicos de `app/` (sem importar `services/`).
6. Cobertura de 5 a 10 testes unitários em `tests/cli/` com `ruff` e `mypy --strict` limpos.
