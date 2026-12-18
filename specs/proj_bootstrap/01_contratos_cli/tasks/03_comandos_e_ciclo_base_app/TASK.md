---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on:
  - 02_estado_abstrato_e_execution_result
allowed_wiring_files:
  - src/py_sdd_toolkit/app/__init__.py
fast_track: false
---

# Task 03: Comandos Atômicos, Contexto Compartilhado e Ciclo de Vida `app/base/`

## 1. Objetivo
Implementar a hierarquia de comandos (`BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`), o contexto compartilhado base (`AppConfig`, `SharedContext`) e as abstrações centrais de `app/base/` (`BaseContainer`, `BaseUseCase` com validação de estado em duas fases, pilha LIFO fixa, `rollback()` e captura centralizada de erros, e `BaseOrchestrator` como fábrica de `BaseUseCase`).

## 2. Dependências Prévias
- `02_estado_abstrato_e_execution_result` (fornece `AbstractState`, `NeutralState`, `StateSnapshot`, `StateValidatorPort`, `ExecutionResult`, além de `exceptions.py`, `models.py` e `SkillRegistry` da Task 01).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `src/py_sdd_toolkit/app/exceptions.py` — `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`, `IrreversibleCommandError` (Task 01).
- `src/py_sdd_toolkit/app/registry/skills.py` — `SkillRegistry` (Task 01).
- `src/py_sdd_toolkit/app/state/` — `AbstractState`, `NeutralState`, `StateValidatorPort` (Task 02).
- `src/py_sdd_toolkit/app/results/` — `ExecutionResult`, `ResultStatus`, `ErrorCode`, `WarningItem`, `WorkflowContext`, `NextAction` (Tasks 01–02).
- `docs/references/code_conventions/config_and_globals.md:1-8` — configuração tipada via `SharedContext`, sem estado global mutável.

## 4. Escopo de Criação/Alteração da Task
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/commands.py` — `BaseCommand(ABC, Generic[TInput, TOutput])` com `execute()` e `undo()` abstratos; `ReversibleCommand(BaseCommand[TInput, TOutput], ABC)`; `IrreversibleCommand(BaseCommand[TInput, TOutput], ABC)` com `undo()` lançando `IrreversibleCommandError`.
  - `src/py_sdd_toolkit/app/context.py` — `AppConfig(BaseModel)` (`project_root: Path`, `debug: bool = False`) e `SharedContext` imutável com `config`, `state_validator` e `skill_registry` (o campo `action_registry` será conectado na Task 04 via `allowed_wiring_files`).
  - `src/py_sdd_toolkit/app/base/__init__.py` — fachada do subpacote `app.base` (`__all__`).
  - `src/py_sdd_toolkit/app/base/container.py` — `BaseContainer(ABC, Generic[TOrchestrator])` recebendo `SharedContext` e definindo `build() -> TOrchestrator`.
  - `src/py_sdd_toolkit/app/base/use_case.py` — `BaseUseCase(ABC, Generic[TInput, TOutput])` com `action: ClassVar[str]`, `required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)`, pilha LIFO fixa `_executed_commands`, `_run_command()`, `rollback()` idempotente, validação em duas fases (`validate_invariants` -> `assert_preconditions` -> `evaluated_state.to_snapshot()`), tradução de `ApplicationError` e captura de `Exception` inesperada com log em `stderr`, além de validação de `next_action` via protocolo estrutural compatível com `ActionRegistry` e via `SkillRegistry`.
  - `src/py_sdd_toolkit/app/base/orchestrator.py` — `BaseOrchestrator(ABC, Generic[TInput, TOutput])` com `create_use_case()` abstrato e `execute(input_dto)` criando nova instância de `BaseUseCase` por execução.
- **Wiring (`allowed_wiring_files`):**
  - `src/py_sdd_toolkit/app/__init__.py` — reexportar comandos, contexto e classes base.

## 5. Critérios Objetivos de Conclusão
1. `ReversibleCommand` executa `execute()` e `undo()`; `IrreversibleCommand.undo()` lança `IrreversibleCommandError`.
2. `BaseContainer` monta `BaseOrchestrator` a partir de `SharedContext`, e cada chamada a `BaseOrchestrator.execute()` instancia um novo `BaseUseCase` sem estado residual entre chamadas.
3. `BaseUseCase.run()` com `required_states = (NeutralState,)` executa sem exigir `state_validator` e preenche `state` com `NeutralState().to_snapshot()`; quando exige estado não neutro, falha com `ERROR`/`INTERNAL_ERROR` se `state_validator` estiver ausente e aplica Fase 1 (`CORRUPTED`) antes de Fase 2 (`BLOCKED`).
4. Falha durante `_execute()` aciona `rollback()` desfazendo apenas os `ReversibleCommand` concluídos em ordem LIFO; falhas durante `undo()` geram `WarningItem` + log em `stderr` sem sobrescrever o erro original; `rollback()` é idempotente.
5. Exceções não herdadas de `ApplicationError` escapando de `_execute()` são convertidas em `ExecutionResult` com `status = ERROR` e `error.code = INTERNAL_ERROR` (registrando log em `stderr`).
6. `next_action` presente no resultado é validado contra `action_registry` e `skill_registry` quando configurados.
7. Cobertura de 5 a 10 testes unitários em `tests/app/` com `ruff` e `mypy --strict` limpos.
