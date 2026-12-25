---
approved: true
implemented: true
task_type: task
spec_version: 1
depends_on:
  - 00_01_01_gestao_de_erros
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 07: Comandos Atômicos (`app/commands/`)

## 1. Objetivo
Implementar o subpacote `app/commands/` definindo a hierarquia abstrata de comandos atômicos reutilizáveis (`BaseCommand` com `execute()` e `undo()`, `ReversibleCommand` e `IrreversibleCommand`) e a exceção de domínio `IrreversibleCommandError` herdando de `InternalApplicationError`.

## 2. Dependências Prévias
- `00_01_01_gestao_de_erros` (fornece `InternalApplicationError` em `app/error_handling/`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/error_handling/exceptions.py` — `InternalApplicationError` (Task 01).
- `docs/references/code_conventions/classes.md` — convenções de classes de comportamento e contratos explícitos.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/commands/__init__.py` — fachada pública de `app.commands` (`__all__`).
  - `src/py_sdd_toolkit/app/commands/exceptions.py` — `IrreversibleCommandError(InternalApplicationError)`.
  - `src/py_sdd_toolkit/app/commands/base.py` — `BaseCommand(ABC, Generic[TInput, TOutput])` com `execute()` e `undo()` abstratos; `ReversibleCommand(BaseCommand[TInput, TOutput], ABC)`; `IrreversibleCommand(BaseCommand[TInput, TOutput], ABC)` implementando `undo()` lançando `IrreversibleCommandError`.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` e `IrreversibleCommandError`.

## 5. Contratos e Snippets de Referência

### `app/commands/exceptions.py`
```python
from py_sdd_toolkit.app.error_handling.exceptions import InternalApplicationError


class IrreversibleCommandError(InternalApplicationError):
    def __init__(self, command_name: str) -> None:
        super().__init__(f"Comando irreversível não suporta rollback: {command_name}.")
```

### `app/commands/base.py`
```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from py_sdd_toolkit.app.commands.exceptions import IrreversibleCommandError

TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")


class BaseCommand(ABC, Generic[TInput, TOutput]):
    @abstractmethod
    def execute(self, input_dto: TInput) -> TOutput: ...

    @abstractmethod
    def undo(self) -> None: ...


class ReversibleCommand(BaseCommand[TInput, TOutput], ABC):
    """Subclasse explícita para comandos atômicos com reversão real em undo()."""


class IrreversibleCommand(BaseCommand[TInput, TOutput], ABC):
    def undo(self) -> None:
        raise IrreversibleCommandError(type(self).__name__)
```

## 6. Critérios Objetivos de Conclusão
1. `BaseCommand` e `ReversibleCommand` são abstratos e exigem implementação de `execute()` e `undo()`.
2. Subclasse concreta de `ReversibleCommand` executa `execute()` e reverte estado em `undo()`.
3. Subclasse concreta de `IrreversibleCommand` exige apenas `execute()` e lança `IrreversibleCommandError` ao chamar `undo()`.
4. `IrreversibleCommandError` herda de `InternalApplicationError` (`status=ERROR`, `code=INTERNAL_ERROR`) e inclui o nome da classe do comando na mensagem.
5. Cobertura de 5 a 7 testes unitários em `tests/app/commands/` com `ruff` e `mypy --strict` limpos.
