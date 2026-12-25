---
approved: true
implemented: true
task_type: refactor
requires_tests: false
spec_version: 9
depends_on:
  - 00_01_16_bugfix_use_case_lifecycle
  - 00_01_17_bugfix_cli_emissao_e_quoting
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
  - src/py_sdd_toolkit/app/registry/__init__.py
allowed_existing_files:
  - src/py_sdd_toolkit/app/error_handling/exceptions.py
  - src/py_sdd_toolkit/app/results/status.py
  - src/py_sdd_toolkit/app/results/models/next_action.py
  - src/py_sdd_toolkit/app/registry/actions/models.py
  - src/py_sdd_toolkit/app/registry/actions/registry.py
  - src/py_sdd_toolkit/app/base/use_case/logger.py
  - src/py_sdd_toolkit/cli/router/executor.py
fast_track: false
---

# Task 18: Refatoração Arquitetural e Simplificação em `app/` e `cli/` (`R1`, `R2`, `R6`, `R7`)

## 1. Objetivo
Aplicar estritamente as quatro melhorias estruturais de código aprovadas em [REVIEW.md](../../REVIEW.md), **sem alterar comportamento observável, sem quebrar contratos públicos e sem alterar nenhum arquivo de teste em `tests/`**:
- **`R1` (eliminar ciclos de importação entre subpacotes de `app/`):**
  - Extrair os enums primitivos compartilhados (`ResultStatus` e `ActionActor`) para o módulo folha neutro `src/py_sdd_toolkit/app/enums.py` (dependendo exclusivamente de `enum.StrEnum`, sem dependências em nenhum subpacote de `app/`):
    - Atualizar `src/py_sdd_toolkit/app/error_handling/exceptions.py` para importar `ResultStatus` de `py_sdd_toolkit.app.enums` (eliminando `error_handling -> results`) e manter `src/py_sdd_toolkit/app/results/status.py` como reexport transparente (`from py_sdd_toolkit.app.enums import ResultStatus` + `__all__ = ["ResultStatus"]`).
    - Atualizar `src/py_sdd_toolkit/app/registry/actions/registry.py` com `from __future__ import annotations`, importando `ActionActor` de `py_sdd_toolkit.app.enums` e movendo `NextAction` para `if TYPE_CHECKING:` (eliminando `registry.actions -> results`), mantendo `src/py_sdd_toolkit/app/results/models/next_action.py` com import e reexport explícito de `ActionActor` (`__all__ = ["ActionActor", "NextAction"]`).
    - Em `src/py_sdd_toolkit/app/registry/actions/models.py`, mover `BaseOrchestrator` para `if TYPE_CHECKING:` junto com `SharedContext` (`R2`), eliminando a aresta em runtime `registry.actions -> base` (o arquivo já utiliza `from __future__ import annotations` sobre `@dataclass(frozen=True)`).
  - Com o grafo de subpacotes de `app/` estritamente acíclico (DAG), remover os contornos `# isort: split` e comentários de ordenação frágil em `src/py_sdd_toolkit/app/__init__.py` e `src/py_sdd_toolkit/app/registry/__init__.py`.
- **`R2` (tipar `ActionDescriptor.orchestrator_factory` com `SharedContext` via `TYPE_CHECKING`):**
  - Substituir `Callable[[Any], BaseOrchestrator[Any, Any]]` por `Callable[[SharedContext], BaseOrchestrator[Any, Any]]` em `src/py_sdd_toolkit/app/registry/actions/models.py:23`, importando `SharedContext` (e `BaseOrchestrator`, ver `R1`) sob `if TYPE_CHECKING:`.
- **`R6` (remover código morto em `UseCaseLoggerFactory`):**
  - Remover `_assert_logger_type()` e o parâmetro redundante `logger_type` de `_configure_stderr`, `_configure_null` e `_configure_propagate` em `src/py_sdd_toolkit/app/base/use_case/logger.py:23-86`, mantendo o despacho por dicionário `builders: dict[LoggerType, Callable[[logging.Logger], logging.Logger]]` e a guarda `if builder is None: raise InternalApplicationError(...)`.
- **`R7` (eliminar lookup duplicado em `CliActionExecutor`):**
  - Resolver `descriptor = self._action_registry.get(action_name)` uma única vez em `CliActionExecutor` (`src/py_sdd_toolkit/cli/router/executor.py:31-65`), preservando `__call__` enxuto delegando para `_execute` (conforme verificação AST da suíte existente) e passando `descriptor: ActionDescriptor` para `_build_input_dto` e `_execute_action`.

> **Restrição inviolável (`sdd-refactor`):** zero alteração de comportamento observável e zero criação, edição, remoção ou renomeação de arquivos em `tests/`. Todos os `test_hash` dos `TESTS.md` da spec devem permanecer 100% idênticos.

## 2. Dependências Prévias
- `00_01_16_bugfix_use_case_lifecycle` e `00_01_17_bugfix_cli_emissao_e_quoting` (todos os bugfixes e seus testes TDD implementados e travados por hash antes da refatoração estrutural).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referências em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md) e [../../REVIEW.md](../../REVIEW.md):
- `src/py_sdd_toolkit/app/__init__.py:1-51` — fachada de `app/` contendo `# isort: split` (linhas 25-28).
- `src/py_sdd_toolkit/app/registry/__init__.py:1-18` — fachada de `app/registry/` contendo `# isort: split` (linhas 8-10).
- `src/py_sdd_toolkit/app/error_handling/exceptions.py:5-11` — import reverso `from py_sdd_toolkit.app.results.status import ResultStatus`.
- `src/py_sdd_toolkit/app/results/status.py:1-11` — definição atual de `ResultStatus`.
- `src/py_sdd_toolkit/app/results/models/next_action.py:25-31` — definição atual de `ActionActor`.
- `src/py_sdd_toolkit/app/registry/actions/models.py:11-24` — import em runtime de `BaseOrchestrator` e `ActionDescriptor.orchestrator_factory` tipado com `Any`.
- `src/py_sdd_toolkit/app/registry/actions/registry.py:12,48-57` — import em runtime de `ActionActor` e `NextAction` a partir de `app/results/models/next_action.py`.
- `src/py_sdd_toolkit/app/base/use_case/logger.py:23-86` — `UseCaseLoggerFactory` com `_assert_logger_type` e repasse redundante de `logger_type`.
- `src/py_sdd_toolkit/cli/router/executor.py:31-65` — `CliActionExecutor` com dois `self._action_registry.get(action_name)`.

## 4. Escopo de Criação/Alteração da Task

```text
src/py_sdd_toolkit/
├── app/
│   ├── __init__.py                    # [A] Remove # isort: split e ordena imports (R1)
│   ├── enums.py                       # [C] Define ResultStatus e ActionActor como folha
│   │                                  #     pura sem dependências em app/ (R1)
│   ├── error_handling/
│   │   └── exceptions.py              # [A] Importa ResultStatus de app.enums (R1)
│   ├── results/
│   │   ├── status.py                  # [A] Reexporta ResultStatus preservando API pública (R1)
│   │   └── models/
│   │       └── next_action.py         # [A] Importa e reexporta ActionActor de app.enums (R1)
│   ├── registry/
│   │   ├── __init__.py                # [A] Remove # isort: split e ordena imports (R1)
│   │   └── actions/
│   │       ├── models.py              # [A] Move BaseOrchestrator e tipa orchestrator_factory
│   │       │                          #     com SharedContext via TYPE_CHECKING (R1, R2)
│   │       └── registry.py            # [A] Importa ActionActor de app.enums e move
│   │                                  #     NextAction para TYPE_CHECKING (R1)
│   └── base/
│       └── use_case/
│           └── logger.py              # [A] Remove _assert_logger_type e parâmetro
│                                      #     redundante logger_type em _configure_* (R6)
└── cli/
    └── router/
        └── executor.py                # [A] Resolve ActionDescriptor uma única vez em
                                       #     _execute() mantendo __call__ enxuto (R7)
```

Os arquivos listados em `allowed_wiring_files` e `allowed_existing_files` cobrem exatamente os itens `R1`, `R2`, `R6` e `R7` aprovados em `REVIEW.md`. As fachadas `app/error_handling/__init__.py` e `app/results/__init__.py` não devem ser alteradas, mantendo seus `__all__` idênticos ao contrato existente.

## 5. Contratos e Snippets de Referência

### `R1` — `app/enums.py`, `app/results/status.py`, `app/results/models/next_action.py` e `app/registry/actions/registry.py`
```python
# src/py_sdd_toolkit/app/enums.py
"""Enums primitivos compartilhados da camada de aplicacao."""

from enum import StrEnum


class ResultStatus(StrEnum):
    """Status semantico de execucao da camada de aplicacao."""

    OK = "ok"
    BLOCKED = "blocked"
    CORRUPTED = "corrupted"
    ERROR = "error"


class ActionActor(StrEnum):
    """Ator responsavel por executar a proxima acao sugerida."""

    AGENT = "agent"
    HUMAN = "human"
```

```python
# src/py_sdd_toolkit/app/results/status.py
from py_sdd_toolkit.app.enums import ResultStatus

__all__ = ["ResultStatus"]
```

```python
# src/py_sdd_toolkit/app/results/models/next_action.py (trecho)
from py_sdd_toolkit.app.enums import ActionActor
from py_sdd_toolkit.app.registry.skills.models import SkillDescriptor

__all__ = ["ActionActor", "NextAction"]
```

```python
# src/py_sdd_toolkit/app/registry/actions/registry.py (trecho)
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from py_sdd_toolkit.app.enums import ActionActor
from py_sdd_toolkit.app.error_handling.codes import ErrorCode
from py_sdd_toolkit.app.error_handling.exceptions import BlockedActionError
from py_sdd_toolkit.app.registry.actions.exceptions import (
    ActionNotFoundError,
    DuplicateActionError,
)
from py_sdd_toolkit.app.registry.actions.models import ActionDescriptor

if TYPE_CHECKING:
    from py_sdd_toolkit.app.results.models.next_action import NextAction
```

### `R1` + `R2` — `app/registry/actions/models.py`
```python
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from py_sdd_toolkit.app.state.base import AbstractState, NeutralState

if TYPE_CHECKING:
    from py_sdd_toolkit.app.base.orchestrator import BaseOrchestrator
    from py_sdd_toolkit.app.context import SharedContext


@dataclass(frozen=True)
class ActionDescriptor:
    action: str
    description: str
    input_model: type[BaseModel]
    orchestrator_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]]
    required_states: tuple[type[AbstractState], ...] = (NeutralState,)
```

### `R6` — `app/base/use_case/logger.py`
```python
class UseCaseLoggerFactory:
    @classmethod
    def create(
        cls,
        name: str,
        logger_type: LoggerType = LoggerType.STDERR,
    ) -> logging.Logger:
        builders: dict[LoggerType, Callable[[logging.Logger], logging.Logger]] = {
            LoggerType.STDERR: cls._configure_stderr,
            LoggerType.NULL: cls._configure_null,
            LoggerType.PROPAGATE: cls._configure_propagate,
        }
        builder = builders.get(logger_type)
        if builder is None:
            raise InternalApplicationError(f"Tipo de logger não suportado: '{logger_type}'.")
        logger = logging.getLogger(name)
        logger.handlers.clear()
        return builder(logger)
```

### `R7` — `cli/router/executor.py`
```python
class CliActionExecutor:
    def __call__(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        return self._execute(action_name, raw_input, binding)

    def _execute(
        self,
        action_name: str,
        raw_input: TInput,
        binding: CliCommandBindingProtocol[TInput],
    ) -> ResultProtocol[Any]:
        descriptor = self._action_registry.get(action_name)
        input_dto = self._build_input_dto(descriptor, raw_input, binding)
        return self._execute_action(descriptor, input_dto)
```

## 6. Critérios Objetivos de Conclusão
1. (`R1`) Importar isoladamente em processo Python limpo qualquer módulo ou subpacote de `app/` (`app.enums`, `app.error_handling`, `app.results`, `app.results.models`, `app.registry`, `app.registry.skills`, `app.registry.actions`, `app.commands`, `app.state`, `app.base`, `app.context`, `app.bootstrap`, `app`) funciona em qualquer ordem sem erro de importação circular; `app/__init__.py` e `app/registry/__init__.py` não contêm `# isort: split`.
2. (`R2`) `ActionDescriptor.orchestrator_factory` está tipado como `Callable[[SharedContext], BaseOrchestrator[Any, Any]]` via `TYPE_CHECKING`, passando limpo em `uv run mypy .`.
3. (`R6`) `UseCaseLoggerFactory._assert_logger_type` foi removido e os métodos `_configure_*` recebem exclusivamente `logger: logging.Logger`, preservando o comportamento idêntico para `STDERR`, `NULL`, `PROPAGATE` e tipo inválido.
4. (`R7`) `CliActionExecutor` chama `self._action_registry.get(action_name)` apenas uma vez por invocação e mantém `__call__` como delegação pura para `self._execute(...)`.
5. Nenhum arquivo em `tests/` foi criado, editado, removido ou renomeado (`git diff -- tests/` vazio) e todos os `test_hash` registrados nos `TESTS.md` da spec permanecem idênticos.
6. Suíte completa (`SDD_TEST_CMD`) 100% verde e `SDD_CHECK_CMD` (`ruff` + `mypy --strict`) limpo.
