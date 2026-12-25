---
approved: true
implemented: true
needs_review: false
spec_version: 9
base_commit: "4de75fbc4b97bd0fcacf337f960467f5ff83ecb9b44ab77c8d337a072e17f2a6"
---

# Spec: Contratos Basilares de Aplicação (`app/`) e Borda CLI (`sdd` / `sdd_agent`)

## 1. Objetivo e Escopo

### 1.1 Objetivo
Estabelecer a fundação tipada e extensível de contratos do `py-sdd-toolkit` **de dentro para fora**, cobrindo:
1. A separação formal de exceções entre `services/` e `app/` (com exceções semânticas próprias do projeto);
2. O protocolo agnóstico de resultado tipado (`ResultProtocol` / `ExecutionResult[TOutput]`);
3. O gancho abstrato de máquina de estados (`AbstractState`, `NeutralState`, `StateSnapshot` gerado pelo próprio estado, `StateValidatorPort`);
4. As abstrações centrais de composição, execução e registro em `app/` (`SharedContext`, `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`, `BaseContainer`, `BaseOrchestrator`, `BaseUseCase` com pilha LIFO embutida, `ActionRegistry` e `SkillRegistry`);
5. A borda CLI dual (`cli/` e `main.py`) para os entrypoints `sdd` (humano) e `sdd_agent` (JSON + JSON Schema);
6. O alinhamento normativo em `docs/references/` (`architecture_standard/app_layer.md`, `architecture.md` e menções relacionadas em `architecture_standard/README.md` e `checklist.md`) e a criação de duas skills utilitárias complementares: uma skill universal distribuível para criação de `use_case` (`sdd-create-use-case`) e uma skill específica do `py-sdd-toolkit` que conversa com ela para criação de comandos (`toolkit-create-command`).

### 1.2 Dentro do Escopo
- Adição de `pydantic>=2.0` às dependências de runtime em `pyproject.toml` para validação fail-fast de DTOs e geração determinística de JSON Schema.
- Hierarquia base do gestor central de erros de aplicação (`app/error_handling/`: `ErrorCode`, `ErrorViolation`, `ExecutionError`, `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`), exceções específicas em cada submódulo de domínio (`app/registry/skills/exceptions.py`, `app/registry/actions/exceptions.py`, `app/commands/exceptions.py`) e convenção de exceções especializadas herdadas da stdlib em `services/`.
- Pacote `app/results/` com `status.py` (`ResultStatus`), subpacote `models/` (`WarningItem`, `ActionActor`, `NextAction`), `ResultProtocol[TOutput_co]`, `ExecutionResult[TOutput_co]` (modelo imutável com helpers de inspeção de erros) e `ExecutionResultFactory` (`factory.py`, fábrica dedicada separada do modelo).
- Pacote `app/state/` com hierarquia abstrata de estados (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`), subpacote `models/` (`WorkflowContext`, `StateSnapshot` compondo os estados tipados com serialização determinística para `str`) e `StateValidatorPort` (gancho em duas fases: Fase 1 invariantes -> `CORRUPTED`; Fase 2 pré-condições -> `BLOCKED`).
- Contratos de `app/`: `SharedContext` (`app/context.py`), `SharedContextFactory` (`app/bootstrap.py`), pacote `app/commands/` (`BaseCommand` com `execute()` e `undo()`, `ReversibleCommand`, `IrreversibleCommand` e `IrreversibleCommandError`), `BaseContainer`, `BaseOrchestrator` (fábrica de `UseCase`) e `BaseUseCase` (`run()` + pilha LIFO fixa + `rollback()`) (`app/base/`), e subpacotes `app/registry/skills/` (`SkillDescriptor`, `SkillRegistry`, exceções de skill) e `app/registry/actions/` (`ActionDescriptor`, `ActionRegistry`, `ActionInputValidator`, exceções de ação).
- Borda `cli/` (`cli/models.py`, `cli/utils/`, `cli/formatters/`, `cli/parser/`, `cli/router/`, `cli/runner/`) e entrypoint mínimo `main.py` expondo `main` (`sdd`) e `main_agent` (`sdd_agent`) via `CliRunnerFactory`, incluindo consulta de JSON Schema por ação, validação de entrada JSON no `sdd_agent`, flag global `--json` no `sdd`, mapeamento `ResultStatus -> exit_code` e formatação de `next_action` por modo.
- Atualização da documentação normativa de `docs/references/` para refletir os novos contratos da camada `app/` e criação das skills utilitárias `.agents/skills/sdd-create-use-case/SKILL.md` (universal, distribuível pelo `py-sdd-toolkit`) e `.agents/skills/toolkit-create-command/SKILL.md` (específica deste projeto, compondo com `sdd-create-use-case`).

### 1.3 Fora do Escopo
- Implementação de casos de uso e comandos funcionais concretos (`init` em `02_init_projeto`, `update`, `doctor`, `gate`, `status`, `next`, etc.).
- Implementação concreta da máquina de estados (`services/domain/state_machine/` — `SpecState`, `TaskState`, `validate_invariants`, `evaluate_current_state`, `assert_command_state` e `BranchContextLoader`).
- Implementação concreta de comandos reversíveis de filesystem (que serão construídos nos casos de uso concretos usando `ReversibleCommand`).
- Revisão das specs irmãs já marcadas com `needs_review: true` (`02_init_projeto` e `03_autodocumentacao_readme_dominio`), que ocorrerá em sessões próprias de `sdd-planning`.

---

## 2. Código Existente Relacionado

Levantamento completo registrado em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md). Principais ponteiros existentes relevantes (repositório em estado greenfield em `src/py_sdd_toolkit/`):

- `src/py_sdd_toolkit/__init__.py:1-5` — raiz atual do pacote (`__version__ = "0.1.0"`).
- `pyproject.toml:15-21` — dependências de runtime (atualmente apenas `pyyaml>=6.0`, ainda sem `pydantic`) e entrypoints já declarados `sdd = "py_sdd_toolkit.main:main"` e `sdd_agent = "py_sdd_toolkit.main:main_agent"`.
- `pyproject.toml:34-50` — configuração determinística de `pytest`, `ruff` (`py311`, regras `E/F/I/N/UP/B/SIM/RUF`) e `mypy` (`strict = true`).
- `AGENTS.md:7-10` — comandos determinísticos `SDD_TEST_CMD` e `SDD_CHECK_CMD`.
- `docs/references/architecture.md:7-33` e `docs/references/architecture_standard/app_layer.md:1-26` — documentação normativa alvo de atualização.
- `docs/references/architecture_standard/README.md:39-76` e `docs/references/architecture_standard/checklist.md:14-45` — fronteiras de camadas e critérios de auditoria.
- `docs/references/code_conventions/dtos_and_models.md:1-8`, `exceptions.md:1-7` e `config_and_globals.md:1-8` — convenções vigentes de Pydantic imutável, exceções explícitas e configuração via `SharedContext`.
- `tests/conftest.py:1` — ponto inicial da suíte de testes (vazio).

---

## 3. Arquitetura e Componentes

A arquitetura segue rigorosamente as fronteiras de dependência de `docs/references/architecture_standard/README.md` e `docs/references/architecture.md`, respeitando granularidade por arquivo (`docs/references/code_conventions/granularity.md`: 1 classe de comportamento por arquivo; máx. 4–5 estruturas de dados por arquivo):

```text
src/py_sdd_toolkit/
├── main.py                       # Entrypoint mínimo: expõe main() e main_agent() delegando para CliRunnerFactory
├── cli/                          # Borda fina (importa apenas app/ e stdlib)
│   ├── __init__.py
│   ├── models.py                 # CliMode e STATUS_TO_EXIT_CODE
│   ├── utils/                    # Submódulo de utilitários puros da camada CLI
│   │   ├── __init__.py           # Reexporta resolve_exit_code, params_to_cli_flags e serialize_json (__all__)
│   │   ├── exit_code.py          # resolve_exit_code
│   │   ├── flags.py              # params_to_cli_flags (Mapping -> flags CLI com shlex.quote)
│   │   └── json.py               # serialize_json (normalização de BaseModel + json.dumps UTF-8)
│   ├── formatters/               # Submódulo de formatação de saída (SRP + composição)
│   │   ├── __init__.py           # Reexporta protocolo, modelos e formatters (__all__)
│   │   ├── models.py             # SCHEMA_VERSION, ResultFormatterProtocol, FormattedNextAction e JsonEnvelope
│   │   ├── next_action.py        # NextActionFormatter (callable)
│   │   ├── json.py               # JsonResultFormatter (callable: envelope JSON ACI de 10 chaves)
│   │   └── human.py              # HumanResultFormatter (callable: renderização textual legível)
│   ├── parser/                   # Submódulo de bindings de parse/render por modo
│   │   ├── __init__.py           # Reexporta CliCommandBindingProtocol, CliHumanCommandBinding e CliAgentCommandBinding (__all__)
│   │   ├── models.py             # CliCommandBindingProtocol
│   │   ├── human.py              # CliHumanCommandBinding e defaults do modo humano
│   │   └── agent.py              # CliAgentCommandBinding e defaults do modo agente
│   ├── router/                   # Submódulo de roteamento CLI dual por composição
│   │   ├── __init__.py           # Reexporta CliRouter, CliRouterFactory, CliIO, protocolos e colaboradores (__all__)
│   │   ├── models.py             # HumanInvocation, AgentSchemaRequest, AgentActionInvocation e alias AgentInvocation
│   │   ├── ports.py              # CliResultEmitterProtocol e CliModeDispatcherProtocol
│   │   ├── streams/              # Streams, Null Objects e estratégias simétricas de stdin/stdout/stderr
│   │   │   ├── __init__.py       # Reexporta protocolos, CliIO, Null Objects, resolvers de stdin e writers de saída (__all__)
│   │   │   ├── ports.py          # StdinPort, OutputStreamPort, StdinResolverProtocol e StreamWriterProtocol
│   │   │   ├── models.py         # CliIO (defaults seguros: NullStdin, NullOutputStream, NullOutputStream)
│   │   │   ├── null_stdin.py     # NullStdin (read() -> "", isatty() -> True)
│   │   │   ├── null_output.py    # NullOutputStream (write(data) -> len(data))
│   │   │   ├── passthrough_stdin.py # PassthroughStdinResolver[T] (função identidade de repasse sem consumir stdin)
│   │   │   ├── agent_stdin.py    # AgentStdinResolver (prioriza --input, depois pipe não-TTY, fallback "{}")
│   │   │   ├── stdout_writer.py  # StdoutWriter (escreve linha em io.stdout)
│   │   │   ├── stderr_writer.py  # StderrWriter (escreve linha em io.stderr)
│   │   │   └── noop_writer.py    # NoOpOutputWriter (descarte silencioso de saída)
│   │   ├── parsers/              # Parsers puros de argv por modo (isolados de cli/parser/)
│   │   │   ├── __init__.py       # Reexporta HumanArgvParser e AgentArgvParser (__all__)
│   │   │   ├── human.py          # HumanArgvParser (extrai flag --json em qualquer posição, action opcional e args)
│   │   │   └── agent.py          # AgentArgvParser (detecta schema/--schema, action e --input; valida flags)
│   │   ├── emitters/             # Tradução de ApplicationError e emissão por composição
│   │   │   ├── __init__.py       # Reexporta map_application_error e CliResultEmitter (__all__)
│   │   │   ├── error_mapper.py   # map_application_error(action, exc) -> ExecutionResult[Never]
│   │   │   └── emitter.py        # CliResultEmitter (compõe formatters e StreamWriterProtocol de resultado/erro)
│   │   ├── dispatchers/          # Dispatchers concretos por modo seguindo CliModeDispatcherProtocol
│   │   │   ├── __init__.py       # Reexporta HumanModeDispatcher e AgentModeDispatcher (__all__)
│   │   │   ├── human.py          # HumanModeDispatcher (modo humano com suporte a --json)
│   │   │   └── agent.py          # AgentModeDispatcher (modo agente JSON + consulta de JSON Schema)
│   │   ├── executor.py           # CliActionExecutor (pipeline comum ActionRegistry -> binding -> ActionInputValidator -> orchestrator; + input_schema)
│   │   ├── router.py             # CliRouter (despachante puro por composição via registry Mapping[CliMode, CliModeDispatcherProtocol])
│   │   └── factory.py            # CliRouterFactory (monta o grafo padrão de CliRouter)
│   └── runner/                   # Submódulo de bootstrap, execução e erro inesperado da borda CLI (OCP)
│       ├── __init__.py           # Reexporta protocolos, CliModeSpec, DEFAULT_MODE_SPECS, io_factories, CliBootstrapErrorHandler, CliRunner e CliRunnerFactory (__all__)
│       ├── models.py             # CliModeSpec (io_factory e force_json_errors por modo)
│       ├── io_factories.py       # build_human_io, build_agent_io e DEFAULT_MODE_SPECS (MappingProxyType)
│       ├── ports.py              # CliRunnerProtocol e CliBootstrapErrorHandlerProtocol
│       ├── error_handler.py      # CliBootstrapErrorHandler (traceback -> stderr + JSON/humano -> exit_code 3)
│       ├── runner.py             # CliRunner (execução isolada por invocação sem duplicar modos)
│       └── factory.py            # CliRunnerFactory (registry imutável Mapping[CliMode, CliModeSpec] + composição de SharedContextFactory/CliRouterFactory)
└── app/                          # Camada de aplicação (NUNCA importa cli/)
    ├── __init__.py
    ├── context.py                # AppConfig e SharedContext
    ├── bootstrap.py              # SharedContextFactory (bootstrap agnóstico de interface por invocação)
    ├── error_handling/           # Gestor central de erros (sem erros específicos de domínio)
    │   ├── __init__.py
    │   ├── codes.py              # ErrorCode (catálogo canônico de 16 códigos)
    │   ├── models.py             # ErrorViolation e ExecutionError
    │   └── exceptions.py         # ApplicationError, BlockedActionError, CorruptedStateError, InternalApplicationError
    ├── commands/                 # Comandos atômicos reutilizáveis
    │   ├── __init__.py
    │   ├── exceptions.py         # IrreversibleCommandError
    │   └── base.py               # BaseCommand, ReversibleCommand e IrreversibleCommand
    ├── registry/                 # Registros centrais de ações e skills
    │   ├── __init__.py
    │   ├── skills/               # Submódulo de registro de skills
    │   │   ├── __init__.py
    │   │   ├── models.py         # SkillDescriptor
    │   │   ├── exceptions.py     # SkillNotFoundError e DuplicateSkillError
    │   │   └── registry.py       # SkillRegistry
    │   └── actions/              # Submódulo de registro de ações
    │       ├── __init__.py
    │       ├── models.py         # ActionDescriptor
    │       ├── exceptions.py     # ActionNotFoundError e DuplicateActionError
    │       ├── input_validator.py # ActionInputValidator (parse + validação fail-fast de InputDTO)
    │       └── registry.py       # ActionRegistry
    ├── state/                    # Gancho abstrato da máquina de estados (sem acoplar a D01)
    │   ├── __init__.py
    │   ├── base.py               # AbstractState, AbstractSpecState, AbstractTaskState e NeutralState
    │   ├── models/               # Modelos imutáveis de estado e contexto
    │   │   ├── __init__.py
    │   │   ├── context.py        # WorkflowContext
    │   │   └── snapshot.py       # StateSnapshot (compõe estados tipados + serializador para str)
    │   └── ports.py              # StateValidatorPort
    ├── results/                  # Protocolo de resultado tipado agnóstico de interface
    │   ├── __init__.py
    │   ├── status.py             # ResultStatus
    │   ├── models/               # Modelos imutáveis de resultado
    │   │   ├── __init__.py
    │   │   ├── warning.py        # WarningItem
    │   │   └── next_action.py    # ActionActor e NextAction
    │   ├── protocol.py           # ResultProtocol[TOutput_co]
    │   ├── execution.py          # ExecutionResult[TOutput_co] + helpers de inspeção
    │   └── factory.py            # ExecutionResultFactory (ok, blocked, corrupted, failed)
    └── base/                     # Ciclo de vida de casos de uso e DI
        ├── __init__.py
        ├── container.py          # BaseContainer[TOrchestrator]
        ├── use_case/             # Subpacote do motor BaseUseCase (composição de colaboradores)
        │   ├── __init__.py
        │   ├── logger.py         # LoggerType (StrEnum) e UseCaseLoggerFactory (fábrica de logging.Logger)
        │   ├── ports.py          # LoggerPort, NextActionValidatorPort e SkillValidatorPort
        │   ├── state_validator.py # StatePreconditionValidator (callable de validação em 2 fases)
        │   ├── next_action.py    # NextActionValidator (callable de validação de NextAction)
        │   ├── command_executor.py # CommandExecutor (execução callable + pilha LIFO + rollback)
        │   ├── error_handler.py  # UseCaseErrorHandler (callable de tradução de erros para ExecutionResult)
        │   └── base.py           # BaseUseCase[TInput, TOutput] (dispatch enxuto em run() + composição)
        └── orchestrator.py       # BaseOrchestrator[TInput, TOutput] (fábrica de UseCase)
```

### Direção de Dependências e Fluxo de Execução
1. **`services/`** *(futuros submódulos)*: nunca importa `app/` nem `cli/`. Define suas exceções locais herdando da stdlib Python (`ValueError`, `FileExistsError`, `RuntimeError`, etc.).
2. **`app/`**: nunca importa `cli/`. Desconhece `schema_version`, `exit_code`, flags de terminal ou `stdout`/`stderr` da CLI.
3. **`cli/` e `main.py`**: importam apenas `app/` (nunca `services/domain/` ou `services/integrations/`). Todo comando atravessa o mesmo fluxo:
   ```text
   main.py -> CliRunnerFactory / CliRunner (SharedContextFactory + CliRouterFactory)
           -> CliRouter -> ActionRegistry (resolve ActionDescriptor) -> ActionInputValidator (valida InputDTO)
           -> BaseContainer(SharedContext).build() -> BaseOrchestrator.execute(input_dto)
           -> nova instância BaseUseCase.run(input_dto)
              -> [StateValidatorPort Fase 1 -> Fase 2 -> state.to_snapshot()]
              -> sequência de BaseCommand (pilha LIFO interna do BaseUseCase -> rollback LIFO em falha)
              -> validação de next_action (ActionRegistry + SkillRegistry)
              -> ExecutionResult[TOutput]
           -> JsonResultFormatter / HumanResultFormatter (JSON ACI ou saída humana + exit_code via resolve_exit_code)
   ```

---

## 4. Contratos e Modelo de Dados

Todos os DTOs e modelos de dados usam `pydantic.BaseModel` com `model_config = ConfigDict(frozen=True)` e coleções imutáveis (`tuple`), garantindo imutabilidade e validação *fail-fast*.

### 4.1 Gestão de Erros (`services/` vs. `app/error_handling/` e exceções de domínio)
- **Convenção `services/`:** toda exceção de domínio/integração/utilitário em `services/<camada>/<grupo>/<op>/exceptions.py` herda de uma exceção semântica da stdlib Python (`ValueError`, `FileExistsError`, `FileNotFoundError`, `PermissionError`, `RuntimeError`).
- **Gestor central de erros em `app/error_handling/`** *(centraliza o contrato de erro sem acoplar exceções específicas de domínio)*:
  - `codes.py` — `ErrorCode(StrEnum)`: catálogo canônico de 16 códigos: `PROTECTED_BRANCH`, `BRANCH_MISMATCH`, `AMBIGUOUS_ACTIVE_SPEC`, `GATE_PRECONDITION_FAILED`, `SPEC_VERSION_OUTDATED`, `TEST_COUNT_OUT_OF_BOUNDS`, `TEST_HASH_MISMATCH`, `TESTS_FAILED`, `CHECK_FAILED`, `ARCH_VIOLATION`, `REFS_BROKEN`, `CONFIG_MISSING`, `INVALID_ARGUMENT`, `INVARIANT_VIOLATION`, `CYCLIC_TASK_DEPENDENCY`, `INTERNAL_ERROR`.
  - `models.py` — `ErrorViolation` (`rule: str`, `target: str`, `detail: str`) e `ExecutionError` (`code: ErrorCode`, `message: str`, `violations: tuple[ErrorViolation, ...] = ()`, `log_path: str | None = None`).
  - `exceptions.py` — hierarquia base *(sem uso de exceções genéricas da stdlib como `ValueError` em contratos de `app/`)*:
    - `ApplicationError(Exception)`: raiz das exceções tratadas na camada `app/`, carregando `code: ErrorCode`, `message: str`, `status: ResultStatus`, `violations: tuple[ErrorViolation, ...] = ()`, `log_path: str | None = None`, `next_action: NextAction | None = None`.
    - `BlockedActionError(ApplicationError)`: fixa `status = ResultStatus.BLOCKED`. Usada para bloqueios de pré-condição, validação de entrada, argumentos inválidos, falha de gate/testes/linter ou configuração ausente.
    - `CorruptedStateError(ApplicationError)`: fixa `status = ResultStatus.CORRUPTED`. Usada exclusivamente para violações estruturais de invariantes detectadas na Fase 1.
    - `InternalApplicationError(ApplicationError)`: fixa `status = ResultStatus.ERROR` e `code = ErrorCode.INTERNAL_ERROR`.
- **Exceções específicas por submódulo de domínio** *(herdam das bases de `app/error_handling/`)*:
  - `app/registry/skills/exceptions.py`: `SkillNotFoundError(BlockedActionError)` (`INVALID_ARGUMENT`) e `DuplicateSkillError(InternalApplicationError)`.
  - `app/registry/actions/exceptions.py`: `ActionNotFoundError(BlockedActionError)` (`INVALID_ARGUMENT`) e `DuplicateActionError(InternalApplicationError)`.
  - `app/commands/exceptions.py`: `IrreversibleCommandError(InternalApplicationError)`.
- **Tradução de erros:** comandos e casos de uso capturam exceções específicas de `services/` e lançam a subclasse apropriada de `ApplicationError`. Qualquer exceção não herdada de `ApplicationError` que escape de `_execute()` é capturada por `BaseUseCase.run()`, registrada via `logging` no `stderr` e convertida em `ExecutionResult` com `status = ResultStatus.ERROR` e `error.code = ErrorCode.INTERNAL_ERROR`.

### 4.2 Protocolo de Resultado Tipado (`app/results/`)
- **Status (`status.py`):**
  - `ResultStatus(StrEnum)`: `OK = "ok"`, `BLOCKED = "blocked"`, `CORRUPTED = "corrupted"`, `ERROR = "error"`.
- **Modelos (`models/`):**
  - `warning.py` — `WarningItem`: `code: str`, `message: str`, `target: str | None = None`.
  - `next_action.py` — `ActionActor(StrEnum)` (`AGENT = "agent"`, `HUMAN = "human"`) e `NextAction`: `actor: ActionActor`, `action: str`, `params: Mapping[str, Any] = Field(default_factory=dict)` (armazenado como estrutura imutável/somente leitura), `skill: SkillDescriptor | None = None`, `is_external: bool = False`.
    - Regra de invariante no validador do modelo: se `is_external is True`, `actor` **deve** ser `ActionActor.HUMAN` (ações externas fora do toolkit nunca são atribuídas ao agente).
- **Protocolo (`protocol.py`):**
  - `ResultProtocol(Protocol[TOutput_co])`: define a interface somente leitura exigida por consumidores e pela camada `cli/` (`status`, `action`, `data`, `error: ExecutionError | None`, `warnings`, `next_action`, `context`, `state`, `is_ok`, `has_errors`, `has_warnings`). Não contém `schema_version` nem `exit_code`.
- **Implementação Base (`execution.py`):**
  - `ExecutionResult(BaseModel, Generic[TOutput_co])`: implementa `ResultProtocol[TOutput_co]` com `ConfigDict(frozen=True)`, contendo apenas o modelo de dados, invariantes e inspeção (sem métodos fábrica misturados no modelo).
  - Invariante via `@model_validator`: `status == ResultStatus.OK` exige `error is None`; `status != ResultStatus.OK` exige `error is not None`.
  - Helpers de inspeção: `is_ok`, `has_errors`, `has_warnings`, `has_error_code(code: ErrorCode) -> bool`, `violation_rules() -> tuple[str, ...]`.
- **Fábrica Dedicada (`factory.py`):**
  - `ExecutionResultFactory`: classe fábrica separada responsável por construir instâncias de `ExecutionResult` via `ok(...)`, `blocked(...)`, `corrupted(...)` e `failed(...)`.

### 4.3 Gancho Abstrato de Estado (`app/state/`)
- **Hierarquia Abstrata de Estados (`base.py`):**
  - `AbstractState(ABC)`:
    - `name: ClassVar[str]`
    - `is_neutral: ClassVar[bool] = False`
    - **`to_snapshot(self) -> StateSnapshot` (método do próprio estado):** todo estado concreto é responsável por gerar e retornar seu próprio `StateSnapshot` (evitando montagem manual de snapshots fora do estado).
  - `AbstractSpecState(AbstractState, ABC)`: base abstrata tipada para estados de nível de Spec (futuras implementações concretas em `services/domain/state_machine/`).
  - `AbstractTaskState(AbstractState, ABC)`: base abstrata tipada para estados de nível de Task (futuras implementações concretas em `services/domain/state_machine/`).
  - `NeutralState(AbstractState)`: `name = "NEUTRAL"`, `is_neutral = True`. Estado utilitário padrão que aprova execução incondicionalmente e retorna seu `StateSnapshot` via `to_snapshot()`.
- **Modelos (`models/`):**
  - `context.py` — `WorkflowContext(BaseModel)`: `branch: str | None = None`, `epic: str | None = None`, `spec_dir: str | None = None`, `task_dir: str | None = None`.
  - `snapshot.py` — `StateSnapshot(BaseModel)` (`frozen=True`, `arbitrary_types_allowed=True`):
    - Compõe diretamente os estados tipados: `state: AbstractState`, `spec_state: AbstractSpecState | None = None`, `task_state: AbstractTaskState | None = None` (rejeitando `str` soltas na construção).
    - Propriedades derivadas: `name -> str` (`self.state.name`) e `is_neutral -> bool` (`self.state.is_neutral`).
    - Invariante via `@model_validator(mode="after")`: quando `self.state.is_neutral` é `True`, `spec_state` e `task_state` devem ser `None`.
    - Serialização determinística via `@model_serializer(mode="plain")` para o formato JSON canônico `{"name": str, "is_neutral": bool, "spec_state": str | None, "task_state": str | None}` (convertendo cada estado composto para seu `.name`).
- `StateValidatorPort(Protocol)`:
  - `validate_invariants(self, context: WorkflowContext) -> AbstractState` *(Fase 1: lança `CorruptedStateError` em contradição estrutural; retorna a instância do estado avaliado)*.
  - `assert_preconditions(self, context: WorkflowContext, required_states: tuple[type[AbstractState], ...]) -> AbstractState` *(Fase 2: lança `BlockedActionError` se o estado atual não satisfizer `required_states`; retorna a instância do estado avaliado para que o `BaseUseCase` extraia `state.to_snapshot()`)*.

### 4.4 Contratos de Execução e Registros (`app/`)
- **`SharedContext` (`app/context.py`) e `SharedContextFactory` (`app/bootstrap.py`):**
  - `AppConfig(BaseModel)`: `project_root: Path`, `debug: bool = False`.
  - `SharedContext`: objeto imutável contendo `config: AppConfig`, `state_validator: StateValidatorPort | None = None`, `action_registry: ActionRegistry | None = None` e `skill_registry: SkillRegistry | None = None` (extensível para futuros adapters compartilhados instanciados 1x por execução).
  - `SharedContextFactory`: fábrica estática agnóstica de interface (`create(*, project_root: Path | None = None, debug: bool = False) -> SharedContext`) que instancia um grafo novo de `AppConfig`, `ActionRegistry`, `SkillRegistry` e `SharedContext` por invocação, sem estado global mutável, reutilizável por `cli/` e quaisquer futuras interfaces (`api/`, `workers/`).
- **`BaseCommand`, `ReversibleCommand` e `IrreversibleCommand` (`app/commands/`):**
  - `BaseCommand(ABC, Generic[TInput, TOutput])`: contrato abstrato raiz que envelopa serviços callable de `services/` como passos atômicos reutilizáveis, definindo **ambos** os métodos abstratos `execute(self, input_dto: TInput) -> TOutput` e `undo(self) -> None`.
  - `ReversibleCommand(BaseCommand[TInput, TOutput], ABC)`: herda explicitamente de `BaseCommand[TInput, TOutput]` para comandos que implementam reversão real em `undo(self) -> None`.
  - `IrreversibleCommand(BaseCommand[TInput, TOutput], ABC)`: herda explicitamente de `BaseCommand[TInput, TOutput]` e implementa `undo(self) -> None` lançando `IrreversibleCommandError` (tornando explícito e seguro que o comando não suporta rollback).
- **`BaseContainer` (`app/base/container.py`):**
  - `BaseContainer(ABC, Generic[TOrchestrator])`: recebe `context: SharedContext` no `__init__` e define `build(self) -> TOrchestrator`.
- **`BaseUseCase` e subpacote `app/base/use_case/`:**
  - `logger.py` (`LoggerType` e `UseCaseLoggerFactory`): enum `LoggerType(StrEnum)` (`STDERR`, `NULL`, `PROPAGATE`) e fábrica dedicada que cria/configura `logging.Logger` por nome e tipo (padrão `STDERR`), evitando logger global mutável em nível de módulo.
  - `ports.py` (`LoggerPort`, `NextActionValidatorPort`, `SkillValidatorPort`): protocolos estruturais para logging (`warning` e `exception`), validação de `NextAction` (`validate_next_action`) e validação de `SkillDescriptor` (`validate_skill`), desacoplando `BaseUseCase` e colaboradores de implementações concretas (`logging.Logger`, `ActionRegistry` e `SkillRegistry`).
  - `state_validator.py` (`StatePreconditionValidator`): colaborador *callable* (`__call__(context, *, action) -> StateSnapshot`) responsável pela validação de estado em duas fases (atalho neutro, guarda de `state_validator` ausente, Fase 1 `validate_invariants` -> `CORRUPTED`, Fase 2 `assert_preconditions` -> `BLOCKED` e extração via `evaluated.to_snapshot()`).
  - `next_action.py` (`NextActionValidator`): colaborador *callable* (`__call__(next_action) -> NextAction | None`) que valida `NextAction` contra `action_registry` (`NextActionValidatorPort`) e `skill_registry` (`SkillValidatorPort`) e retorna o `NextAction` validado.
  - `command_executor.py` (`CommandExecutor`): colaborador *callable* (`__call__(command, cmd_input) -> TCmdOut`) que mantém a pilha LIFO interna fixa de todos os `BaseCommand` concluídos e expõe `rollback() -> tuple[WarningItem, ...]` idempotente — desempilha em ordem LIFO invocando `command.undo()` polimorficamente, captura explicitamente `IrreversibleCommandError` (registrando aviso via `LoggerPort.warning` e `WarningItem(code="ROLLBACK_IRREVERSIBLE")`) e exceções inesperadas no `undo()` (registrando via `LoggerPort.exception` e `WarningItem(code="ROLLBACK_FAILED")`), sem interromper o rollback dos comandos restantes nem sobrescrever o erro original.
  - `error_handler.py` (`UseCaseErrorHandler`): colaborador *callable* (`__call__(action, exc, context, state, warnings) -> ExecutionResult[Never]`) que centraliza a tradução de `ApplicationError` (validando `exc.next_action` via `NextActionValidator` e preservando `status`, `error`, `warnings`, `context` e `state`) e de `Exception` inesperada (registrando via `LoggerPort.exception` no `stderr` e retornando `ExecutionResultFactory.failed` com `ErrorCode.INTERNAL_ERROR`).
  - `base.py` (`BaseUseCase(ABC, Generic[TInput, TOutput])`): instância nova por execução (sem estado residual entre chamadas) que compõe os colaboradores acima via métodos `_build_*`.
  - Contrato abstrato e pré-condições: propriedade abstrata `@property @abstractmethod def action(self) -> str` e método abstrato `@abstractmethod def _execute(self, input_dto: TInput) -> TOutput` obrigatórios nas subclasses (enforcement estático no `mypy --strict` e em runtime pelo `ABC`), ganchos opcionais (`required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)`, `_resolve_context`, `_build_next_action`) e pontos de entrada `@final` (`run(input_dto)` e `__call__(input_dto)` delegando para `run`, impedindo subclasses de burlar o ciclo de vida).
  - Recebe opcionalmente `state_validator: StateValidatorPort | None = None`, `action_registry: NextActionValidatorPort | None = None`, `skill_registry: SkillValidatorPort | None = None`, `logger: LoggerPort | None = None`, `logger_type: LoggerType = LoggerType.STDERR` e `initial_state: AbstractState | None = None` no `__init__`.
  - Ciclo determinístico de `run(self, input_dto: TInput) -> ExecutionResult[TOutput]` estruturado como *dispatch* enxuto (`try: _execute_action` / `except Exception: _handle_error`):
    1. Resolve `WorkflowContext` via `_resolve_context(input_dto)` e inicializa `state_snapshot` a partir de `initial_state.to_snapshot()`.
    2. Valida o estado via `StatePreconditionValidator` (`initial_state.to_snapshot()` quando neutro, ou Fase 1 + Fase 2 quando exigir pré-condições).
    3. Executa `_execute(input_dto) -> TOutput` (método abstrato do caso de uso concreto). Passos atômicos passam por `self._run_command(command, cmd_input)`, delegando ao `CommandExecutor`.
    4. Constrói e valida `next_action` de forma combinada (`_build_and_validate_next_action(output)` -> `NextActionValidator`) e retorna `ExecutionResultFactory.ok(...)`.
    5. Em falha (`_handle_error`): executa `self.rollback()` e delega ao `UseCaseErrorHandler` a tradução de `ApplicationError` ou `Exception` inesperada em `ExecutionResult`.
  - `rollback(self) -> None`: método público idempotente que delega ao `CommandExecutor.rollback()` e acumula os avisos retornados em `self._warnings`.
- **`BaseOrchestrator` (`app/base/orchestrator.py`):**
  - `BaseOrchestrator(ABC, Generic[TInput, TOutput])`: atua como **fábrica de `UseCase`**.
  - Define `create_use_case(self) -> BaseUseCase[TInput, TOutput]` (abstrato) e `execute(self, input_dto: TInput) -> ExecutionResult[TOutput]`, garantindo que cada execução receba uma instância limpa de `BaseUseCase` com sua própria pilha LIFO vazia.
- **`ActionRegistry` e `ActionInputValidator` (`app/registry/actions/`):**
  - `ActionDescriptor` (`@dataclass(frozen=True)`): `action: str`, `description: str`, `input_model: type[BaseModel]`, `orchestrator_factory: Callable[[SharedContext], BaseOrchestrator[Any, Any]]`, `required_states: tuple[type[AbstractState], ...] = (NeutralState,)`.
  - `ActionRegistry` *(catálogo de ações e validador de `NextAction`)*:
    - `register(descriptor: ActionDescriptor) -> None` (lança `DuplicateActionError` em ação duplicada);
    - `get(action: str) -> ActionDescriptor` (verifica com `has(action)` e lança `ActionNotFoundError` se não encontrada);
    - `has(action: str) -> bool` e `list_actions() -> tuple[ActionDescriptor, ...]`;
    - `input_schema(action: str) -> dict[str, Any]` (retorna `descriptor.input_model.model_json_schema()`);
    - `validate_next_action(next_action: NextAction) -> None` (se `next_action.is_external` for `False`, exige que `next_action.action` exista no registro lançando `ActionNotFoundError`; se `is_external` for `True`, exige `actor == ActionActor.HUMAN`).
  - `ActionInputValidator` (`input_validator.py`, colaborador *callable* dedicado):
    - `__call__(descriptor: ActionDescriptor, raw_payload: str | Mapping[str, Any]) -> BaseModel` (parseia JSON quando `str` via `_parse_payload` e valida contra `descriptor.input_model`; erros de JSON ou `ValidationError` viram `BlockedActionError(INVALID_ARGUMENT)` com `ErrorViolation` por campo).
- **`SkillRegistry` (`app/registry/skills/`):**
  - `SkillDescriptor(BaseModel)` (`frozen=True`): `name: str`, `description: str`.
  - `SkillRegistry`:
    - `register(descriptor: SkillDescriptor) -> None` (lança `DuplicateSkillError` em skill duplicada);
    - `get(name: str) -> SkillDescriptor` (lança `SkillNotFoundError` se não encontrada);
    - `skills` (`@property` retornando `tuple[SkillDescriptor, ...]` e `@skills.setter` aceitando `Iterable[SkillDescriptor]` com validação atômica de duplicidade via `DuplicateSkillError`);
    - `has(name: str) -> bool`;
    - `validate_skill(skill: SkillDescriptor) -> None` (garante que a skill referenciada em `NextAction.skill` está registrada, lançando `SkillNotFoundError` caso contrário).

### 4.5 Borda CLI Dual (`cli/` e `main.py`)
- **`cli/models.py`:**
  - `CliMode(StrEnum)`: `HUMAN = "human"`, `AGENT = "agent"`.
  - `STATUS_TO_EXIT_CODE`: mapeamento imutável exclusivo da camada CLI `{OK: 0, BLOCKED: 1, CORRUPTED: 2, ERROR: 3}`.
- **`cli/utils/`:**
  - `exit_code.py` — `resolve_exit_code(status: ResultStatus) -> int`: resolve o `exit_code` da CLI a partir de `STATUS_TO_EXIT_CODE`.
  - `flags.py` — `params_to_cli_flags(params: Mapping[str, Any]) -> str`: converte parâmetros chave-valor em flags CLI determinísticas (chaves ordenadas, `snake_case` -> `--kebab-case`, omissão de `None`/`False`, flag booleana para `True`, repetição de sequências e escape seguro com `shlex.quote`).
  - `json.py` — `serialize_json(value: Any, *, sort_keys: bool = False) -> str`: normaliza `BaseModel` via `model_dump(mode="json")` e serializa em JSON UTF-8 (`ensure_ascii=False`), centralizando a serialização JSON dos formatadores da CLI.
  - `__init__.py` — fachada do submódulo exportando `resolve_exit_code`, `params_to_cli_flags` e `serialize_json` via `__all__`.
- **`cli/formatters/`:**
  - `models.py` — constante exclusiva da camada CLI `SCHEMA_VERSION = "1.0"`, protocolo `ResultFormatterProtocol(Protocol)` (`__call__(result: ResultProtocol[Any]) -> str`), DTO `FormattedNextAction` (`actor`, `command`, `skill`) e DTO `JsonEnvelope` (modelo Pydantic imutável garantindo exatamente as 10 chaves fixas de primeiro nível do contrato ACI da `NOTA_20261214` com `state` e `warnings` da ideação):
    ```json
    {
      "schema_version": "1.0",
      "status": "ok",
      "exit_code": 0,
      "command": "<action>",
      "context": {"branch": null, "epic": null, "spec_dir": null, "task_dir": null},
      "state": {"name": "NEUTRAL", "is_neutral": true, "spec_state": null, "task_state": null},
      "data": {},
      "warnings": [],
      "error": null,
      "next_action": null
    }
    ```
  - `next_action.py` — `NextActionFormatter` (*callable*): adapta `NextAction` conforme `CliMode` (`sdd <action> ...` em modo humano via `params_to_cli_flags`, `sdd_agent <action> --input '...'` em modo agente, ou literal quando `is_external=True`, com `skill = next_action.skill.name` ou `None`), retornando `FormattedNextAction`. Reutilizado por composição em `JsonResultFormatter` e `HumanResultFormatter`.
  - `json.py` — `JsonResultFormatter` (*callable* implementando `ResultFormatterProtocol`): recebe `mode: CliMode` e `next_action_formatter: NextActionFormatter | None = None`, monta `JsonEnvelope` (usando `resolve_exit_code` de `cli/utils/`) via `build_envelope(result)` e serializa para JSON UTF-8 via `__call__(result)`.
  - `human.py` — `HumanResultFormatter` (*callable* implementando `ResultFormatterProtocol`): recebe `next_action_formatter: NextActionFormatter | None = None` e renderiza texto legível de terminal estruturado em seções (cabeçalho com status/ação, dados, warnings, erro/violações e próximo passo sugerido via `NextActionFormatter(..., CliMode.HUMAN)`).
  - `__init__.py` — fachada do submódulo exportando `SCHEMA_VERSION`, `ResultFormatterProtocol`, `FormattedNextAction`, `JsonEnvelope`, `NextActionFormatter`, `JsonResultFormatter` e `HumanResultFormatter` via `__all__`.
- **`cli/parser/`:**
  - `models.py` — `CliCommandBindingProtocol(Protocol[TInput_contra])`: contrato estrutural de binding de comando com `action: str`, `parse_args: Callable[[TInput_contra], str | Mapping[str, Any]]` e `render: ResultFormatterProtocol`.
  - `human.py` — `CliHumanCommandBinding`: dataclass imutável implementando `CliCommandBindingProtocol[Sequence[str]]` para o modo humano, com seus defaults locais (`parse_args` retornando `{}` e `render` via `default_factory=HumanResultFormatter`).
  - `agent.py` — `CliAgentCommandBinding`: dataclass imutável implementando `CliCommandBindingProtocol[str]` para o modo agente, com seus defaults locais (`parse_args` *pass-through*/identidade retornando o payload bruto inalterado e `render` via `default_factory` retornando `JsonResultFormatter(mode=CliMode.AGENT)`).
  - `__init__.py` — fachada do submódulo exportando `CliCommandBindingProtocol`, `CliHumanCommandBinding` e `CliAgentCommandBinding` via `__all__`.
- **`cli/router/` (Subpacote de Roteamento Dual por Composição):**
  - **`streams/` (Tratamento simétrico de `stdin`, `stdout` e `stderr`):**
    - `ports.py`: `StdinPort` (`read`, `isatty`), `OutputStreamPort` (`write`), `StdinResolverProtocol[TRawInput_contra, TResolvedInput_co]` e `StreamWriterProtocol`.
    - `null_stdin.py` (`NullStdin`: `read() -> ""`, `isatty() -> True`, nunca bloqueia) e `null_output.py` (`NullOutputStream`: `write(data) -> len(data)`, descarte silencioso).
    - `models.py`: `CliIO` (`@dataclass(frozen=True)`) com defaults seguros (`stdin=NullStdin()`, `stdout=NullOutputStream()`, `stderr=NullOutputStream()`), isolando completamente `cli/router/` de acesso implícito a `sys.stdin`/`sys.stdout`/`sys.stderr`.
    - Estratégias *callable* (`__call__` apenas delegando a método privado semântico): `PassthroughStdinResolver[T]` (identidade de repasse para modos sem `stdin`), `AgentStdinResolver` (`--input` -> pipe não-TTY -> `"{}"`), `StdoutWriter`, `StderrWriter` e `NoOpOutputWriter`.
  - **`parsers/` (Parsers puros de `argv`, isolados de `cli/parser/`):**
    - `HumanArgvParser` (*callable*): extrai `--json` em qualquer posição, subcomando opcional e argumentos restantes em `HumanInvocation`.
    - `AgentArgvParser` (*callable*): identifica consulta de schema (`schema <action>` ou `<action> --schema`) retornando `AgentSchemaRequest` ou execução (`<action> [--input <json>]`) retornando `AgentActionInvocation`, rejeitando flags inválidas com `BlockedActionError(INVALID_ARGUMENT)`.
  - **`emitters/`:**
    - `map_application_error(action, exc) -> ExecutionResult[Never]`: traduz `ApplicationError` preservando `status` (`BLOCKED`, `CORRUPTED`, `ERROR`), `code`, `message`, `violations`, `log_path` e `next_action` via `ExecutionResultFactory`.
    - `CliResultEmitter` (implementa `CliResultEmitterProtocol`): compõe `default_formatter`, `error_formatter`, `result_writer` e `error_writer`, permitindo montar sem duplicação o emissor JSON (`StdoutWriter` em resultado e erro) e o emissor humano (`StdoutWriter` em resultado e `StderrWriter` em erro).
  - **`executor.py` (`CliActionExecutor`, *callable*):** centraliza o pipeline comum `ActionRegistry.get -> binding.parse_args -> ActionInputValidator -> orchestrator_factory(context).execute` e expõe `input_schema(action)` para consultas de schema.
  - **`dispatchers/` (implementam `CliModeDispatcherProtocol` com `__call__` enxuto delegando a `_dispatch`):**
    - **`AgentModeDispatcher` (`CliMode.AGENT`):** responde a `sdd_agent schema <action>` / `sdd_agent <action> --schema` com envelope JSON (`status: "ok"`, `data: {"action": ..., "json_schema": ...}`); para execução, resolve o payload via `AgentStdinResolver`, obtém o `CliAgentCommandBinding`, executa via `CliActionExecutor` e emite exclusivamente um único JSON válido em `io.stdout` (inclusive em `ApplicationError`), sem prompts interativos.
    - **`HumanModeDispatcher` (`CliMode.HUMAN`):** parseia `argv` via `HumanArgvParser`, seleciona o emitter (`json_emitter` se `--json`, senão `human_emitter`), aplica `PassthroughStdinResolver` nos argumentos, executa via `CliActionExecutor` com `CliHumanCommandBinding` e emite JSON canônico em `io.stdout` (com `--json`) ou saída legível via `binding.render` em `io.stdout` (e `HumanResultFormatter` em `io.stderr` em `ApplicationError`).
  - **`router.py` (`CliRouter`):** despachante puro por composição que mantém um registry imutável `Mapping[CliMode, CliModeDispatcherProtocol]` e expõe unicamente `dispatch(mode: CliMode, argv: Sequence[str], *, io: CliIO | None = None) -> int` (sem métodos hardcoded por modo; lança `BlockedActionError(INVALID_ARGUMENT)` para modo não registrado).
  - **`factory.py` (`CliRouterFactory`):** fábrica dedicada que monta o grafo padrão de `CliRouter` (`CliActionExecutor`, `HumanModeDispatcher`, `AgentModeDispatcher` e seus emitters/parsers/resolvers).
- **`cli/runner/` (Subpacote de Bootstrap, Execução e Erro de Borda da CLI):**
  - `models.py` (`CliModeSpec`): dataclass imutável definindo `io_factory: Callable[[], CliIO]` e `force_json_errors: bool = False`, sem importar `sys`.
  - `io_factories.py` (`build_human_io`, `build_agent_io` e `DEFAULT_MODE_SPECS`): concentra as fábricas que conectam os streams do processo (`sys.stdin`/`sys.stdout`/`sys.stderr`) ao `CliIO` (`HUMAN`: `stdout=sys.stdout, stderr=sys.stderr` mantendo `NullStdin` padrão; `AGENT`: `stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr`) e o mapeamento imutável padrão `DEFAULT_MODE_SPECS: Mapping[CliMode, CliModeSpec]` (`MappingProxyType`).
  - `ports.py`: protocolos estruturais com `@abstractmethod` — `CliRunnerProtocol` (`__call__(argv: Sequence[str] | None = None) -> int`) e `CliBootstrapErrorHandlerProtocol` (`__call__(exc, *, mode, as_json, io) -> int`).
  - `error_handler.py` (`CliBootstrapErrorHandler`, herda explicitamente de `CliBootstrapErrorHandlerProtocol`): captura/trata exceções inesperadas de bootstrap/despacho, escreve o traceback via `traceback.print_exception(exc, file=io.stderr)`, constrói `ExecutionResultFactory.failed(action="bootstrap", error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)))`, emite envelope JSON em `io.stdout` (via `StdoutWriter` + `JsonResultFormatter`) em modo agente/`--json` ou saída legível em `io.stderr` (via `StderrWriter` + `HumanResultFormatter`) no modo humano textual, retornando `exit_code = 3`.
  - `runner.py` (`CliRunner`, herda explicitamente de `CliRunnerProtocol`): executa uma invocação isolada compondo `mode`, `router_factory`, `io_factory`, `error_handler` e `force_json_errors` (`__call__` delega exclusivamente para `_run`), resolvendo `argv` (`sys.argv[1:]` quando `None`), instanciando `io` e `router` frescos por chamada e delegando exceções inesperadas ao `error_handler` sem duplicar fluxo entre modos.
  - `factory.py` (`CliRunnerFactory`): mantém um registry imutável `Mapping[CliMode, CliModeSpec]` (`HUMAN` com `stdout=sys.stdout, stderr=sys.stderr` e `NullStdin` padrão; `AGENT` com `stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr` e `force_json_errors=True`), aberto a extensão (OCP) via injeção de `mode_specs`, `context_factory`, `router_factory` e `error_handler`. Monta o grafo padrão via `SharedContextFactory.create(...)` + `CliRouterFactory.create(...)` (validando presença de `context.action_registry` com `InternalApplicationError`) e lança `BlockedActionError(INVALID_ARGUMENT)` para modo não registrado.
- **`main.py` (Entrypoint Mínimo):**
  - Sem lógica de bootstrap, sem `try/except`, sem construção de router e sem acesso direto a `sys.*` ou `app/`.
  - Expõe apenas os dois entrypoints de 1 linha declarados em `pyproject.toml`: `main(argv: Sequence[str] | None = None) -> int` (`CliRunnerFactory().create(CliMode.HUMAN)(argv)`) e `main_agent(argv: Sequence[str] | None = None) -> int` (`CliRunnerFactory().create(CliMode.AGENT)(argv)`).

### 4.6 Alinhamento Documental (`docs/references/`)
- **Padrão universal (`docs/references/architecture_standard/` — 100% agnóstico de domínio):** atualizar `app_layer.md`, `README.md` e `checklist.md` para adotar como padrão universal da camada `app/` (a) `app/base` (módulo ou subpacote) com `BaseContainer`, `BaseOrchestrator` como fábrica de `BaseUseCase` (instanciando um `BaseUseCase` limpo por execução, sem estado residual entre chamadas, e centralizando nele o ciclo de vida e a captura/mapeamento uniforme de exceções), e (b) a fronteira genérica de exceções (`services/` define exceções locais herdando da stdlib Python sem importar `app/` ou `<interface>/`; `app/` centraliza captura e mapeamento na base de execução). **Proibido** introduzir contratos específicos do `py-sdd-toolkit` (`SkillRegistry`, `ActionRegistry`, `ErrorCode`, `BlockedActionError`, `CorruptedStateError`, `StateValidatorPort`, `ResultProtocol`, `cli/`/`sdd_agent`, `exit_code`) no padrão universal.
- **Especialização do projeto (`docs/references/architecture.md` — enxuta e normativa):** atualizar com o mapa de alto nível e os invariantes auditáveis específicos do `py-sdd-toolkit` (`app/error_handling/`, `app/results/`, `app/state/`, `app/commands/`, `app/base/`, `app/registry/`, `app/context.py`, `app/bootstrap.py`, `cli/`, `main.py`, separação de `exit_code`/`schema_version` na CLI, validação de estado em duas fases, registro de ações/skills e `allowed_wiring_files`), sem incluir receitas operacionais passo a passo (que serão tratadas em skill interna dedicada).

### 4.7 Skills Utilitárias de Caso de Uso e Comandos (`.agents/skills/`)
- **Skill universal distribuível (`sdd-create-use-case`):** skill utilitária transversal em `.agents/skills/sdd-create-use-case/SKILL.md` (destinada a ser empacotada e distribuída pelo `py-sdd-toolkit` em `resources/skills/` no `02_init_projeto`), 100% agnóstica de domínio. Guia a criação de novos casos de uso em `app/use_cases/<caso_de_uso>/` (`__init__.py`, `container.py`, `orchestrator.py`, `use_case.py`), injeção via `SharedContext`/`BaseContainer`, fábrica `BaseOrchestrator -> BaseUseCase` limpo por execução, integração com `services/` por DTOs e portas, testes com *doubles*/*fakes* e ponto explícito de composição/extensão com eventuais regras/skills específicas do projeto em `docs/references/architecture.md`.
- **Skill específica do projeto (`toolkit-create-command`):** skill utilitária interna deste repositório em `.agents/skills/toolkit-create-command/SKILL.md` (prefixo `toolkit-*` para não ser distribuída em `resources/` aos projetos usuários). Conversa explicitamente com `sdd-create-use-case` (reaproveitando o esqueleto universal de `use_case` sem duplicá-lo) e adiciona os contratos próprios do `py-sdd-toolkit`: criação e execução de comandos atômicos (`BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` via `_run_command` e rollback LIFO), `InputDTO`/`OutputDTO` Pydantic imutáveis, `required_states` / `StateValidatorPort`, mapeamento de exceções para `app/error_handling/`, `NextAction` + `SkillDescriptor`, retorno via `ExecutionResult` (`ResultProtocol`), registro em `ActionRegistry`/`SkillRegistry` e bindings duais na borda `cli/` (`CliHumanCommandBinding`, `CliAgentCommandBinding`, `CliRouter`).

---

## 5. Restrições Não-Funcionais

- **Isolamento estrito de camadas:** `services/` nunca importa `app/` ou `cli/`; `app/` nunca importa `cli/`; `cli/` nunca importa `services/`.
- **Tipagem estrita e lint:** todo código novo deve passar com zero erros em `uv run ruff check . && uv run mypy .` (`mypy` com `strict = true` em Python 3.11+).
- **Sem estado residual entre execuções:** nenhuma instância de `BaseUseCase`, `ActionRegistry`, `SkillRegistry` ou `CliRouter` pode manter estado global mutável em nível de módulo; cada execução instancia seu próprio `BaseUseCase`.
- **Segregação rigorosa `stdout` vs. `stderr`:** em `sdd_agent` e `sdd --json`, `stdout` deve conter única e exclusivamente um objeto JSON válido parseável por `json.loads()`; logs e tracebacks técnicos vão exclusivamente para `stderr`.
- **Execução não-bloqueante em `sdd_agent`:** o modo agente nunca invoca `input()` ou prompts interativos.
- **Granularidade:** arquivos coesos respeitando os limites de `docs/references/code_conventions/granularity.md` e sem *God Objects*.

---

## 6. Critérios de Aceite Macro

- [ ] `pyproject.toml` declara `pydantic>=2.0` e o ambiente executa `SDD_TEST_CMD` e `SDD_CHECK_CMD` com sucesso.
- [ ] Gestor central de erros em `app/error_handling/` (`ErrorCode`, `ErrorViolation`, `ExecutionError`, `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`) e exceções de domínio em seus respectivos submódulos (`ActionNotFoundError`, `DuplicateActionError`, `SkillNotFoundError`, `DuplicateSkillError`, `IrreversibleCommandError`) mapeiam deterministicamente para `BLOCKED`, `CORRUPTED` e `ERROR`, e exceções não tratadas são capturadas em `BaseUseCase.run()` como `ERROR` (`INTERNAL_ERROR`).
- [ ] `ResultProtocol[TOutput_co]`, `ExecutionResult[TOutput_co]`, `ExecutionResultFactory` e `ExecutionError` operam de forma tipada e imutável sem `schema_version` nem `exit_code`, separando modelo e fábrica, com validação de invariante `status`/`error` e helpers de inspeção.
- [ ] `AbstractState`, `AbstractSpecState`, `AbstractTaskState` e `NeutralState` geram seus próprios `StateSnapshot` tipados via `to_snapshot()` (serializáveis para `str` no JSON canônico sem aceitar strings soltas); `StateValidatorPort` permite validar Fase 1 (`CORRUPTED`) e Fase 2 (`BLOCKED`) no `BaseUseCase` sem acoplar estados concretos de `D01`.
- [ ] `BaseCommand` define `execute()` e `undo()`, `ReversibleCommand` implementa reversão, `IrreversibleCommand.undo()` lança `IrreversibleCommandError`, `BaseContainer` monta o `BaseOrchestrator` (fábrica de `UseCase`) e `BaseUseCase` mantém pilha LIFO fixa com `rollback()` LIFO sem estado residual entre chamadas.
- [ ] `ActionRegistry`, `ActionInputValidator` e `SkillRegistry` registram ações e skills com exceções semânticas de duplicidade/ausência, validam `InputDTO` (fail-fast com `ErrorViolation` por campo), geram JSON Schema determinístico por ação e validam `NextAction` (`action` registrada, `skill` tipada registrada em `SkillRegistry`, e `is_external=True` apenas para `human`).
- [ ] `CliRouter`, `cli/formatters/`, `cli/parser/`, `cli/runner/`, `SharedContextFactory` e `main.py` expõem `sdd` (com `--json`) e `sdd_agent` (com JSON em `--input`/`stdin` e consulta de JSON Schema), emitindo apenas JSON válido em `stdout` e `exit_code` correto (`0`, `1`, `2`, `3`).
- [ ] `docs/references/architecture_standard/` (`README.md`, `app_layer.md`, `checklist.md`) adota como padrão universal e agnóstico de domínio `app/base` (módulo ou subpacote), `BaseOrchestrator` como fábrica de `BaseUseCase` limpo por execução e a fronteira genérica de exceções (`services/` stdlib vs. captura centralizada em `app/`), sem vazar contratos específicos do `py-sdd-toolkit`, enquanto `docs/references/architecture.md` documenta de forma enxuta e normativa a especialização do projeto de forma consistente com o padrão.
- [ ] Skills `.agents/skills/sdd-create-use-case/SKILL.md` (universal, agnóstica e distribuível pelo `py-sdd-toolkit`) e `.agents/skills/toolkit-create-command/SKILL.md` (específica deste projeto, compondo explicitamente com `sdd-create-use-case`) criadas e coerentes com `architecture_standard/` e `architecture.md`.
- [ ] Suíte completa de testes unitários espelhando `src/py_sdd_toolkit/` 100% verde e `ruff` + `mypy --strict` limpos.

---

## 7. Painel de Tasks

<!-- SDD-TASKS-START -->
| Task | Tipo | Spec Version | Depende de | Status |
|---|---|---|---|---|
| [00_01_01_gestao_de_erros](tasks/00_01_01_gestao_de_erros/TASK.md) | `task` | `1` | `-` | `implemented` |
| [00_01_02_skill_registry](tasks/00_01_02_skill_registry/TASK.md) | `task` | `1` | `00_01_01_gestao_de_erros` | `implemented` |
| [00_01_03_modelos_e_contexto_estado](tasks/00_01_03_modelos_e_contexto_estado/TASK.md) | `task` | `2` | `00_01_01_gestao_de_erros` | `implemented` |
| [00_01_04_estados_abstratos_e_validador](tasks/00_01_04_estados_abstratos_e_validador/TASK.md) | `task` | `2` | `00_01_01_gestao_de_erros`, `00_01_03_modelos_e_contexto_estado` | `implemented` |
| [00_01_05_modelos_resultado](tasks/00_01_05_modelos_resultado/TASK.md) | `task` | `1` | `00_01_01_gestao_de_erros`, `00_01_02_skill_registry` | `implemented` |
| [00_01_06_protocolo_e_execution_result](tasks/00_01_06_protocolo_e_execution_result/TASK.md) | `task` | `3` | `00_01_01_gestao_de_erros`, `00_01_03_modelos_e_contexto_estado`, `00_01_05_modelos_resultado` | `implemented` |
| [00_01_07_comandos_atomicos](tasks/00_01_07_comandos_atomicos/TASK.md) | `task` | `1` | `00_01_01_gestao_de_erros` | `implemented` |
| [00_01_08_ciclo_de_vida_app](tasks/00_01_08_ciclo_de_vida_app/TASK.md) | `task` | `4` | `00_01_02_skill_registry`, `00_01_04_estados_abstratos_e_validador`, `00_01_06_protocolo_e_execution_result`, `00_01_07_comandos_atomicos` | `implemented` |
| [00_01_09_action_registry](tasks/00_01_09_action_registry/TASK.md) | `task` | `5` | `00_01_01_gestao_de_erros`, `00_01_04_estados_abstratos_e_validador`, `00_01_05_modelos_resultado`, `00_01_08_ciclo_de_vida_app` | `implemented` |
| [00_01_10_contexto_e_container](tasks/00_01_10_contexto_e_container/TASK.md) | `task` | `1` | `00_01_02_skill_registry`, `00_01_04_estados_abstratos_e_validador`, `00_01_08_ciclo_de_vida_app`, `00_01_09_action_registry` | `implemented` |
| [00_01_11_cli_models_e_formatter](tasks/00_01_11_cli_models_e_formatter/TASK.md) | `task` | `6` | `00_01_06_protocolo_e_execution_result` | `implemented` |
| [00_01_12_cli_router](tasks/00_01_12_cli_router/TASK.md) | `task` | `7` | `00_01_09_action_registry`, `00_01_10_contexto_e_container`, `00_01_11_cli_models_e_formatter` | `implemented` |
| [00_01_13_main_composition_root](tasks/00_01_13_main_composition_root/TASK.md) | `task` | `8` | `00_01_02_skill_registry`, `00_01_09_action_registry`, `00_01_10_contexto_e_container`, `00_01_11_cli_models_e_formatter`, `00_01_12_cli_router` | `implemented` |
| [00_01_14_alinhamento_documentacao](tasks/00_01_14_alinhamento_documentacao/TASK.md) | `docs` | `9` | `00_01_13_main_composition_root` | `implemented` |
| [00_01_15_skills_use_case_e_comandos](tasks/00_01_15_skills_use_case_e_comandos/TASK.md) | `docs` | `9` | `00_01_14_alinhamento_documentacao` | `implemented` |
| [00_01_16_bugfix_use_case_lifecycle](tasks/00_01_16_bugfix_use_case_lifecycle/TASK.md) | `bugfix` | `9` | `00_01_15_skills_use_case_e_comandos` | `implemented` |
| [00_01_17_bugfix_cli_emissao_e_quoting](tasks/00_01_17_bugfix_cli_emissao_e_quoting/TASK.md) | `bugfix` | `9` | `00_01_15_skills_use_case_e_comandos` | `implemented` |
| [00_01_18_refactor_arquitetura_e_simplicidade](tasks/00_01_18_refactor_arquitetura_e_simplicidade/TASK.md) | `refactor` | `9` | `00_01_16_bugfix_use_case_lifecycle`, `00_01_17_bugfix_cli_emissao_e_quoting` | `implemented` |
| [00_01_19_docs_referencia_testes](tasks/00_01_19_docs_referencia_testes/TASK.md) | `docs` | `9` | `00_01_15_skills_use_case_e_comandos` | `implemented` |
| [00_01_20_reorganizacao_espelhamento_testes](tasks/00_01_20_reorganizacao_espelhamento_testes/TASK.md) | `config` | `9` | `00_01_18_refactor_arquitetura_e_simplicidade`, `00_01_19_docs_referencia_testes` | `implemented` |
<!-- SDD-TASKS-END -->

---

## 8. Registro de Versões

<!-- SDD-VERSIONS-START -->
| Versão | Data | Alterações |
|---|---|---|
| `1` | `2026-12-17` | Versão inicial da especificação (contratos basilares de `app/`, gancho abstrato de estado, resultados, comandos, registros, borda `cli/`/`main.py` e alinhamento documental). |
| `2` | `2026-12-21` | Introduzidas `AbstractSpecState` e `AbstractTaskState` em `app/state/base.py` e alterado `StateSnapshot` para compor estados tipados com validação de estado neutro e serialização determinística para `str`. |
| `3` | `2026-12-21` | Tornada covariante a tipagem de `ExecutionResult[TOutput_co]` e extraídos os métodos fábrica (`ok`, `blocked`, `corrupted`, `failed`) para `ExecutionResultFactory` em `app/results/factory.py`. |
| `4` | `2026-12-22` | Decomposto `BaseUseCase` no subpacote `app/base/use_case/` com colaboradores dedicados (`LoggerType`/`UseCaseLoggerFactory`, `ports.py`, `StatePreconditionValidator`, `NextActionValidator`, `CommandExecutor` com pilha LIFO polimórfica e `UseCaseErrorHandler`), além de `@property @abstractmethod action` e `@final` em `run`/`__call__`. |
| `5` | `2026-12-22` | Extraída a validação/parse de `InputDTO` do `ActionRegistry` para `ActionInputValidator` em `app/registry/actions/input_validator.py`, ajustando o fluxo de `CliRouter` (`sdd` e `sdd_agent`) e o alinhamento documental. |
| `6` | `2026-12-22` | Reestruturada a borda `cli/`: movido `STATUS_TO_EXIT_CODE` para `cli/models.py`; criado o subpacote `cli/utils/` (`exit_code.py` com `resolve_exit_code`, `flags.py` com `params_to_cli_flags` e `json.py` com `serialize_json`); promovido `cli/formatter.py` para o subpacote `cli/formatters/` (`models.py`, `next_action.py`, `json.py`, `human.py`) com `ResultFormatterProtocol`, `FormattedNextAction`, `JsonEnvelope`, `NextActionFormatter`, `JsonResultFormatter` e `HumanResultFormatter`; substituído `CliCommandBinding` pelo subpacote `cli/parser/` (`CliCommandBindingProtocol`, `CliHumanCommandBinding` e `CliAgentCommandBinding`) unificando o pipeline de `parse_args`/`render` no `CliRouter`. |
| `7` | `2026-12-22` | Promovido `cli/router.py` ao subpacote composicional `cli/router/`: `CliRouter` reduzido a despachante puro com registry `Mapping[CliMode, CliModeDispatcherProtocol]` e método único `dispatch(mode, argv, *, io=None)`; introduzido `CliRouterFactory`, `CliActionExecutor`, subpacote `streams/` com tratamento simétrico de `stdin`/`stdout`/`stderr` (`StdinPort`/`NullStdin`, `OutputStreamPort`/`NullOutputStream`, `CliIO`, `PassthroughStdinResolver`, `AgentStdinResolver`, `StdoutWriter`, `StderrWriter`, `NoOpOutputWriter`), subpacote `parsers/` (`HumanArgvParser`, `AgentArgvParser`), subpacote `emitters/` (`map_application_error`, `CliResultEmitter`) e subpacote `dispatchers/` (`HumanModeDispatcher`, `AgentModeDispatcher`); atualizado `main.py` para construir via `CliRouterFactory` e despachar com `CliIO` explícito. |
| `8` | `2026-12-23` | Extraídas de `main.py` as responsabilidades de bootstrap e tratamento de erro: introduzido `SharedContextFactory` em `app/bootstrap.py` (agnóstico de interface, reutilizável por futuros fronts como `api/`/`workers/`) e criado o subpacote `cli/runner/` (`CliModeSpec`, `CliRunnerProtocol`, `CliBootstrapErrorHandlerProtocol`, `CliBootstrapErrorHandler`, `CliRunner` e `CliRunnerFactory` com registry imutável por `CliMode` seguindo OCP); `main.py` reduzido a entrypoint mínimo expondo apenas `main()` e `main_agent()` em 1 linha cada delegando para `CliRunnerFactory`. |
| `9` | `2026-12-23` | Separado estritamente o alinhamento documental da Seção 4.6 (Task 14, `task_type: docs`, `requires_tests: false`) entre padrão universal agnóstico (`docs/references/architecture_standard/` com `app/base` módulo/subpacote, `BaseOrchestrator` como fábrica de `BaseUseCase` limpo por execução e fronteira genérica de exceções) e especialização normativa enxuta em `docs/references/architecture.md`; adicionada a Seção 4.7 e a Task 15 (`docs`, `requires_tests: false`) para criar a skill universal distribuível `sdd-create-use-case` e a skill interna `toolkit-create-command` compondo com ela. |
<!-- SDD-VERSIONS-END -->
