---
approved: false
implemented: false
task_type: task
spec_version: 1
depends_on: []
allowed_wiring_files:
  - pyproject.toml
fast_track: false
---

# Task 01: Exceções Semânticas, SkillRegistry e Modelos Base de Resultado

## 1. Objetivo
Adicionar `pydantic>=2.0` às dependências de runtime e estabelecer a fundação tipada sem dependências externas internas da camada `app/`: enums canônicos (`ResultStatus`, `ActionActor`, `ErrorCode`), hierarquia de exceções semânticas (`app/exceptions.py`), registro tipado de skills (`SkillDescriptor`, `SkillRegistry`) e modelos imutáveis de resultado (`ErrorViolation`, `ExecutionError`, `WarningItem`, `NextAction`, `WorkflowContext`).

## 2. Dependências Prévias
Nenhuma (`depends_on: []`).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `pyproject.toml:15-17` — `[project.dependencies]` (adicionar `"pydantic>=2.0"` preservando `"pyyaml>=6.0"`).
- `pyproject.toml:38-50` — regras `ruff` (`py311`, `E/F/I/N/UP/B/SIM/RUF`) e `mypy` (`strict = true`).
- `src/py_sdd_toolkit/__init__.py:1-5` — raiz do pacote Python.
- `docs/references/code_conventions/dtos_and_models.md:1-8` — convenção de `pydantic.BaseModel` com `ConfigDict(frozen=True)` e coleções imutáveis.
- `docs/references/code_conventions/exceptions.md:1-7` — convenção de exceções explícitas.

## 4. Escopo de Criação/Alteração da Task
- **Alteração (`allowed_wiring_files`):**
  - `pyproject.toml`: incluir `"pydantic>=2.0"` em `[project.dependencies]`.
- **Novos arquivos:**
  - `src/py_sdd_toolkit/app/__init__.py` — fachada inicial do pacote `app`.
  - `src/py_sdd_toolkit/app/results/__init__.py` — fachada do subpacote `app.results` (`__all__`).
  - `src/py_sdd_toolkit/app/results/enums.py` — `ResultStatus`, `ActionActor` e `ErrorCode` (catálogo canônico de 16 códigos).
  - `src/py_sdd_toolkit/app/exceptions.py` — `ApplicationError`, `BlockedActionError`, `ActionNotFoundError`, `SkillNotFoundError`, `CorruptedStateError`, `InternalApplicationError`, `DuplicateActionError`, `DuplicateSkillError`, `IrreversibleCommandError` (usando `TYPE_CHECKING` para referências a modelos de `app/results/models.py`, evitando ciclo em runtime).
  - `src/py_sdd_toolkit/app/registry/__init__.py` — fachada do subpacote `app.registry` (`__all__`).
  - `src/py_sdd_toolkit/app/registry/skills.py` — `SkillDescriptor` (`BaseModel`, `frozen=True`) e `SkillRegistry` (`register`, `get`, `has`, `list_skills`, `validate_skill`).
  - `src/py_sdd_toolkit/app/results/models.py` — `ErrorViolation`, `ExecutionError`, `WarningItem`, `NextAction` (com validador de invariante `is_external=True -> actor == ActionActor.HUMAN` e `params` imutável) e `WorkflowContext`.

## 5. Critérios Objetivos de Conclusão
1. `pyproject.toml` declara `pydantic>=2.0` e `uv run pytest`, `uv run ruff check .` e `uv run mypy .` executam limpos.
2. `ResultStatus`, `ActionActor` e `ErrorCode` expõem exatamente os valores canônicos da `SPEC.md` (incluindo os 16 códigos de `ErrorCode`).
3. Toda a hierarquia de `ApplicationError` fixa deterministicamente `status` (`BLOCKED`, `CORRUPTED`, `ERROR`) e códigos padrão nas subclasses folha (`ActionNotFoundError`, `SkillNotFoundError`, `DuplicateActionError`, `DuplicateSkillError`, `IrreversibleCommandError`).
4. `SkillRegistry` registra, consulta, lista e valida `SkillDescriptor` sem estado global mutável, lançando `DuplicateSkillError` em duplicidade e `SkillNotFoundError` em ausência.
5. `ErrorViolation`, `ExecutionError`, `WarningItem`, `WorkflowContext` e `NextAction` são imutáveis (`ConfigDict(frozen=True)`), rejeitam mutação e `NextAction` rejeita `is_external=True` quando `actor != ActionActor.HUMAN`.
6. Cobertura de 5 a 10 testes unitários em `tests/app/` espelhando os módulos criados.
