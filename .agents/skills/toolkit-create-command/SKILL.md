---
name: toolkit-create-command
description: >-
  Skill utilitária interna exclusiva do desenvolvimento do py-sdd-toolkit
  (prefixo toolkit-*, NÃO distribuída em resources/). Compõe com
  sdd-create-use-case para guiar a criação de novos comandos/ações sobre
  BaseCommand, BaseComposer, BaseUseCase, ActionRegistry, SkillRegistry,
  application/error_handling/, ExecutionResult e borda CLI dual (sdd e
  sdd_agent). Não possui gate próprio.
---

# Criação de Comando/Ação do Toolkit (toolkit-create-command)

## 1. Natureza, Escopo e Composição
- Esta skill é utilitária e **exclusiva do desenvolvimento interno deste repositório (`py-sdd-toolkit`)** — usa o prefixo `toolkit-*` e **nunca** deve ser empacotada em `resources/` para projetos usuários.
- **Pré-requisito obrigatório (`sdd-create-use-case`):** use primeiro `.agents/skills/sdd-create-use-case/SKILL.md` para estruturar o esqueleto universal de `src/py_sdd_toolkit/application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`). Esta skill não repete regras genéricas de DI, fachadas ou fronteiras de camadas; ela aplica a especialização normativa de `guidelines/project/architecture.md`.
- Consulte `guidelines/project/architecture.md` antes de editar arquivos de *wiring* (`allowed_wiring_files`). Não altere flags YAML (`approved`, `implemented`) fora da etapa SDD correspondente.

## 2. DTOs de Entrada e Saída (`dtos.py`)
- Defina `InputDTO` e `OutputDTO` do caso de uso em `dtos.py` (opcional quando o caso de uso reutilizar diretamente DTOs de fronteira existentes) com `pydantic.BaseModel` e `model_config = ConfigDict(frozen=True)`.
- Use coleções imutáveis (`tuple`, `MappingProxyType`) e tipos explícitos (`mypy --strict`) para garantir validação *fail-fast* e geração determinística de JSON Schema para `sdd_agent` via `InputDTO.model_json_schema()`.
- Nenhum DTO de `application/` pode carregar `exit_code`, `schema_version` ou detalhes de formatação de terminal.

## 3. Comandos Atômicos (`src/py_sdd_toolkit/application/commands/`)
Quando o caso de uso envolver passos atômicos reutilizáveis ou efeitos colaterais sobre operações de `domain/` e `integrations/`:
- **`ReversibleCommand[TInput, TOutput]`** (`application/commands/base.py`): herde desta classe para operações com efeito colateral reversível (ex.: criação/edição controlada de arquivos), implementando `execute(self, input_dto: TInput) -> TOutput` e a reversão real em `undo(self) -> None`.
- **`IrreversibleCommand[TInput, TOutput]`** (`application/commands/base.py`): herde desta classe para operações somente leitura ou ações não-reversíveis (`undo()` já lança `IrreversibleCommandError` de `application/commands/exceptions.py`).
- Dentro de `BaseUseCase._execute()`, execute cada comando atômico via `self._run_command(command, cmd_input)` (nunca chamando `command.execute(...)` diretamente quando o passo precisar integrar o ciclo transacional). Isso empilha o comando na pilha LIFO local da execução corrente e garante `rollback()` idempotente automático em caso de falha, registrando `WarningItem` (`ROLLBACK_IRREVERSIBLE` / `ROLLBACK_FAILED`) sem sobrescrever o erro original.

## 4. Especialização de `BaseComposer` e `BaseUseCase` (`src/py_sdd_toolkit/application/base/`)
- **`composer.py` (`BaseComposer[TUseCase]` — `application/base/composer.py`):**
  - Recebe `SharedContext` (`self._context`, definido em `application/context.py` com `config`, `state_validator`, `action_registry` e `skill_registry`).
  - Instancia ou reutiliza clients de `integrations/`, injeta-os nos protocolos (`protocols.py`) dos serviços de `domain/` e devolve diretamente o `BaseUseCase` pronto em `build()`, repassando os colaboradores compartilhados de `self._context`.
- **`use_case.py` (`BaseUseCase[TInput, TOutput]` — `application/base/use_case/base.py`):**
  - **Estritamente *stateless* entre execuções:** qualquer estado transitório da chamada (incluindo a pilha LIFO de comandos executados e avisos acumulados) nasce e morre localmente no escopo de `run()`.
  - **Obrigatório implementar (`@abstractmethod`):**
    - `action` (`@property -> str`): identificador canônico da ação (igual ao registrado no `ActionRegistry`);
    - `_execute(self, input_dto: TInput) -> TOutput`: execução principal retornando o `OutputDTO`.
  - **Ganchos opcionais:**
    - `required_states: ClassVar[tuple[type[AbstractState], ...]] = (NeutralState,)` (`application/state/base.py`): defina os estados exigidos quando o comando depender da máquina de estados (`StateValidatorProtocol` executa Fase 1 `validate_invariants` -> `CORRUPTED` e Fase 2 `assert_preconditions` -> `BLOCKED`, extraindo `state.to_snapshot()`);
    - `_resolve_context(self, input_dto: TInput) -> WorkflowContext` (`application/state/models/context.py`);
    - `_build_next_action(self, output: TOutput) -> NextAction | None` (`application/results/models/next_action.py`): informe `actor` (`ActionActor.AGENT` ou `ActionActor.HUMAN`), `action`, `params`, `skill: SkillDescriptor | None` e `is_external: bool` (atenção à invariante: `is_external=True` exige `ActionActor.HUMAN`).
  - **Proteções do ciclo de vida:**
    - Nunca sobrescreva `run()` ou `__call__()` (`@final`). O retorno `ExecutionResult[TOutput]` (`ResultProtocol`) é construído automaticamente via `ExecutionResultFactory` (`application/results/factory.py`).
    - Traduza exceções locais de `domain/` e `integrations/` (herdadas da stdlib) para subclasses de `ApplicationError` (`application/error_handling/exceptions.py`):
      - `BlockedActionError(code=ErrorCode.<CODIGO>, message=..., violations=..., next_action=...)` -> `ResultStatus.BLOCKED`;
      - `CorruptedStateError(code=ErrorCode.<CODIGO>, message=..., violations=...)` -> `ResultStatus.CORRUPTED`;
      - `InternalApplicationError(message=...)` -> `ResultStatus.ERROR` (`ErrorCode.INTERNAL_ERROR`).
    - Use exclusivamente códigos de `ErrorCode` (`application/error_handling/codes.py`) e `ErrorViolation` (`application/error_handling/models.py`). Qualquer exceção inesperada que escapar de `_execute()` será capturada por `UseCaseErrorHandler`, logada em `stderr` e convertida em `ResultStatus.ERROR`.

## 5. Registro em `ActionRegistry`, `SkillRegistry` e Bootstrap (`src/py_sdd_toolkit/application/`)
- **`ActionRegistry` (`application/registry/actions/registry.py`):**
  - Registre um `ActionDescriptor` (`application/registry/actions/models.py`) com:
    - `action`: nome canônico da ação;
    - `description`: descrição concisa;
    - `input_model`: classe `InputDTO` Pydantic;
    - `use_case_factory`: `Callable[[SharedContext], BaseUseCase[Any, Any]]` (normalmente `lambda ctx: MeuComposer(ctx).build()` ou função auxiliar nomeada);
    - `required_states`: mesma tupla declarada no `BaseUseCase`.
  - A validação *fail-fast* do payload contra `input_model` é executada automaticamente por `ActionInputValidator` (`application/registry/actions/input_validator.py`), convertendo erros de JSON/Pydantic em `BlockedActionError(ErrorCode.INVALID_ARGUMENT)` com `ErrorViolation` por campo.
- **`SkillRegistry` (`application/registry/skills/registry.py`):**
  - Toda skill referenciada em `NextAction.skill` (`SkillDescriptor` de `application/registry/skills/models.py`) precisa estar registrada no `SkillRegistry`, pois `NextActionValidator` valida tanto `action` quanto `skill` em runtime.
- **Bootstrap sem estado global (`application/bootstrap.py`):**
  - Registre ações e skills no fluxo de composição de `SharedContextFactory.create(...)` (criando instâncias isoladas por invocação, nunca em globais mutáveis).

## 6. Wiring na Borda CLI Dual (`src/py_sdd_toolkit/cli/`)
- **Binding humano (`CliHumanCommandBinding` — `cli/parser/human.py`):**
  - Defina `action`, `parse_args: Callable[[Sequence[str]], Mapping[str, Any]]` (converte flags/argumentos de terminal no dicionário validado pelo `InputDTO`) e, quando desejar renderização específica, `render: ResultFormatterProtocol` (default: `HumanResultFormatter`).
- **Binding agente (`CliAgentCommandBinding` — `cli/parser/agent.py`):**
  - O padrão já faz *pass-through* do payload JSON bruto e renderiza com `JsonResultFormatter(mode=CliMode.AGENT)`; registre um binding customizado apenas se a ação exigir comportamento diferenciado.
- **Composição de roteamento (`cli/router/factory.py` e `cli/runner/factory.py`):**
  - Plugue os bindings no grafo criado por `CliRouterFactory.create(...)` / `CliRunnerFactory`.
  - Não adicione lógica nem registro de ações diretamente em `src/py_sdd_toolkit/main.py` (entrypoint mínimo).
- **Fluxos garantidos automaticamente pela borda CLI:**
  - `sdd <action> [flags]` (saída humana legível; erro em `stderr`);
  - `sdd <action> [flags] --json` (envelope JSON ACI de 10 chaves em `stdout`);
  - `sdd_agent <action> --input '<json>'` ou via `stdin` não-TTY (JSON exclusivo em `stdout`, sem prompts interativos);
  - `sdd_agent schema <action>` e `sdd_agent <action> --schema` (consulta determinística do JSON Schema do `InputDTO`).

## 7. Checklist Rápido de Testes por Camada
Espelhe os caminhos em `tests/` seguindo `guidelines/py_sdd_toolkit/testing_standard.md` e `guidelines/project/testing.md`:
- **Comandos atômicos (`tests/application/commands/` ou `tests/application/use_cases/<caso_de_uso>/`):**
  - `execute()` produz o efeito esperado;
  - `undo()` reverte o efeito em `ReversibleCommand` e lança `IrreversibleCommandError` em `IrreversibleCommand`.
- **Caso de uso e Composer (`tests/application/use_cases/<caso_de_uso>/`):**
  - Sucesso via `UseCase.run()` (com *doubles* injetados no `__init__` ou montado via `Composer(context).build()`) retornando `ExecutionResult` com `ResultStatus.OK`, `data`, `state` e `next_action` validado contra `ActionRegistry`/`SkillRegistry`;
  - Falha de pré-condição via fake de `StateValidatorProtocol` (Fase 1 -> `CORRUPTED`; Fase 2 -> `BLOCKED`);
  - Tradução de exceções de `domain/` e `integrations/` para `BlockedActionError`/`CorruptedStateError`/`InternalApplicationError`;
  - Falha intermediária acionando rollback LIFO dos comandos já executados e garantia de execução *stateless* sem vazamento de estado entre chamadas consecutivas.
- **Integração na borda CLI (`tests/cli/`):**
  - Despacho via `CliRouter` (`CliRouterFactory.create(...)`) com `CliIO` isolado em memória, sem tocar `sys.*`;
  - Validação de `exit_code` (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`), envelope JSON ACI de 10 chaves em `stdout` (`sdd --json` e `sdd_agent`), `sdd_agent schema <action>` e adaptação de `next_action` por `CliMode`.
