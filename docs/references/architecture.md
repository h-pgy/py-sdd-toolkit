# Arquitetura do Projeto: py-sdd-toolkit

Este documento especializa a arquitetura do repositório `py-sdd-toolkit`, adotando e estendendo [architecture_standard/README.md](architecture_standard/README.md) e [code_conventions/README.md](code_conventions/README.md). Abaixo estão registrados exclusivamente o mapa arquitetural, os invariantes auditáveis e os arquivos de *wiring* específicos deste projeto.

---

## 1. Visão Geral e Borda Dual (`cli/` + `main.py`)

O `py-sdd-toolkit` é um motor determinístico de governança para o fluxo SDD (*Spec-Driven Development*) composto por **skills e ativos** (`resources/`) e uma **CLI dual** (`cli/` + `main.py`) executada sobre os mesmos casos de uso da camada `app/`.

- **`main.py` (Entrypoint mínimo):** expõe exclusivamente `main()` (`sdd`) e `main_agent()` (`sdd_agent`) delegando diretamente para `CliRunnerFactory` (`cli/runner/`), sem lógica de bootstrap, `try/except`, acesso direto a `sys.*` ou imports de `app/`.
- **Dois modos de operação em `cli/`:**
  - `sdd` (modo humano): saída formatada legível em terminal e flag global `--json` para emitir o envelope JSON canônico.
  - `sdd_agent` (modo agente): entrada JSON não-bloqueante (`--input` ou `stdin` não-TTY), consulta de JSON Schema por ação (`schema <action>` / `<action> --schema`) e emissão exclusiva de JSON válido em `stdout`.
- **Estrutura da camada `cli/`:**
  - `cli/models.py`: `CliMode` e `STATUS_TO_EXIT_CODE`.
  - `cli/utils/`: utilitários puros (`resolve_exit_code`, `params_to_cli_flags`, `serialize_json`).
  - `cli/formatters/`: `SCHEMA_VERSION`, `ResultFormatterProtocol`, `FormattedNextAction`, `JsonEnvelope`, `NextActionFormatter`, `JsonResultFormatter` e `HumanResultFormatter`.
  - `cli/parser/`: bindings por modo (`CliCommandBindingProtocol`, `CliHumanCommandBinding`, `CliAgentCommandBinding`).
  - `cli/router/`: roteamento dual por composição (`CliRouter`, `CliRouterFactory`, `CliActionExecutor`, `streams/` com `CliIO` e Null Objects, `parsers/`, `emitters/`, `dispatchers/`).
  - `cli/runner/`: bootstrap e execução isolada por invocação (`CliRunnerFactory`, `CliRunner`, `CliModeSpec`, `CliBootstrapErrorHandler`).
- **Invariantes da borda CLI:**
  - `schema_version`, o envelope JSON ACI de 10 chaves fixas (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`) e o mapeamento `ResultStatus -> exit_code` (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`) pertencem **exclusivamente** a `cli/`. A camada `app/` nunca importa `cli/` nem conhece detalhes de terminal.
  - Em `sdd_agent` e `sdd --json`, `stdout` emite exclusivamente um único objeto JSON válido; logs e tracebacks técnicos vão exclusivamente para `stderr`.
  - `cli/` importa apenas `app/` e stdlib — nunca `services/domain/` ou `services/integrations/`.

---

## 2. Estrutura Normativa e Invariantes da Camada `app/`

Todos os DTOs e modelos de contrato usam `pydantic.BaseModel` imutável (`frozen=True`), com validação *fail-fast* e sem estado global mutável em nível de módulo.

- **Contexto e bootstrap (`app/context.py`, `app/bootstrap.py`):**
  - `AppConfig` e `SharedContext` concentram configuração tipada e dependências compartilhadas (`state_validator`, `action_registry`, `skill_registry`).
  - `SharedContextFactory` cria um grafo limpo por invocação, de forma agnóstica de interface (reutilizável por `cli/` e futuros fronts).
- **Gestão de erros (`app/error_handling/`):**
  - Centraliza `ErrorCode` (catálogo canônico de 16 códigos), `ErrorViolation`, `ExecutionError` e a hierarquia base `ApplicationError` -> `BlockedActionError` (`BLOCKED`), `CorruptedStateError` (`CORRUPTED`) e `InternalApplicationError` (`ERROR` / `INTERNAL_ERROR`).
  - Exceções específicas de submódulo residem em seus respectivos submódulos de domínio herdando dessas bases (`app/registry/skills/exceptions.py`, `app/registry/actions/exceptions.py`, `app/commands/exceptions.py`); submódulos em `services/` definem exceções locais herdando da stdlib Python.
- **Protocolo de resultado (`app/results/`):**
  - Separa modelo e fábrica: `ResultStatus`, `WarningItem`, `ActionActor`, `NextAction`, `ResultProtocol[TOutput_co]`, `ExecutionResult[TOutput_co]` e `ExecutionResultFactory` (`ok`, `blocked`, `corrupted`, `failed`).
  - Invariantes: `ResultStatus.OK` exige `error is None` e demais status exigem `error is not None`; `NextAction.is_external=True` exige `actor == ActionActor.HUMAN`; nenhum modelo de `app/results/` carrega `schema_version` ou `exit_code`.
- **Gancho abstrato de estado (`app/state/`):**
  - Define `AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext`, `StateSnapshot` e `StateValidatorPort`.
  - O estado do fluxo é derivado sob demanda a partir da branch Git e dos artefatos do repositório (sem arquivo de estado paralelo). Todo estado gera seu próprio `StateSnapshot` tipado via `to_snapshot()` (serializável para `str` no JSON).
  - Validação obrigatória em duas fases via `StateValidatorPort`: **Fase 1** (`validate_invariants` -> `CorruptedStateError` / `CORRUPTED`) e **Fase 2** (`assert_preconditions` -> `BlockedActionError` / `BLOCKED`).
- **Comandos atômicos (`app/commands/`):**
  - `BaseCommand` define `execute()` e `undo()` para passos atômicos reutilizáveis que envelopam serviços de `services/`.
  - `ReversibleCommand` implementa reversão real em `undo()`; `IrreversibleCommand.undo()` lança explicitamente `IrreversibleCommandError`.
- **Ciclo de vida e composição (`app/base/`):**
  - `BaseContainer` recebe `SharedContext` e monta o orquestrador (`build()`).
  - `BaseOrchestrator` atua como fábrica de `BaseUseCase`, criando uma instância limpa por execução (`create_use_case()` / `execute()`).
  - `app/base/use_case/` (`BaseUseCase` e colaboradores) expõe `run()` / `__call__()` `@final` executando: validação de estado em duas fases, execução de `BaseCommand` com pilha LIFO fixa e `rollback()` idempotente em falha, validação de `NextAction` contra os registros e tradução centralizada de `ApplicationError` e exceções inesperadas (`INTERNAL_ERROR` + log em `stderr`).
- **Registros (`app/registry/`):**
  - `app/registry/actions/`: `ActionDescriptor`, `ActionRegistry` (catálogo, `input_schema()` e validação de `NextAction`) e `ActionInputValidator` (parse/validação *fail-fast* de `InputDTO` convertendo erros em `BlockedActionError(INVALID_ARGUMENT)`).
  - `app/registry/skills/`: `SkillDescriptor` e `SkillRegistry` (catálogo e validação de `NextAction.skill`).

---

## 3. Skills e Ativos (`resources/`)

O diretório `resources/` reúne as skills SDD, templates de artefatos e documentos de referência distribuídos aos projetos usuários. As skills conduzem o agente no processo; a CLI executa as validações e transições determinísticas de governança.

---

## 4. Arquivos de Wiring Permitidos (`allowed_wiring_files`)

Pela regra de isolamento por task ([code_conventions/task_isolation.md](code_conventions/task_isolation.md)), tasks de implementação (`task_type: task`) criam preferencialmente arquivos `.py` novos; alterações em arquivos de composição e roteamento (*wiring*) de rotina entram em `allowed_wiring_files`, enquanto edições excepcionais em outros arquivos `.py` existentes exigem declaração em `allowed_existing_files` e autorização explícita do usuário. Neste repositório, os arquivos autorizados para *wiring* são:

- fachadas `__init__.py` de pacotes agrupadores (para reexportar novos submódulos via `__all__`, ex.: `services/domain/<grupo>/__init__.py`, `app/__init__.py`, `cli/__init__.py`);
- composição e contexto em `app/`: `app/context.py`, `app/bootstrap.py` e arquivos de registro de ações/skills em `app/registry/`;
- roteamento, runner e bindings em `cli/`: arquivos de registro/composição em `cli/router/`, `cli/runner/` e `cli/parser/`.
