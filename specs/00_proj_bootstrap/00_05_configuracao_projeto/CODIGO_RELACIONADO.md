---
spec: 00_proj_bootstrap/00_05_configuracao_projeto
updated_at: 2026-12-23
---

# Código Relacionado: Inicialização de Projeto (`sdd init`) e Bundle de Resources

## 1. Resumo da Varredura
- Áreas / diretórios inspecionados: `pyproject.toml`, `src/py_sdd_toolkit/` (`main.py`, `app/`, `cli/`), `tests/`, `docs/references/`, `.agents/skills/`, `.claude/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `specs/`
- Padrões já adotados no repositório observados nessas áreas: a fundação da Spec 01 (`00_01_contratos_cli`) já está implementada e testada, incluindo `main.py` mínimo, borda CLI dual (`cli/models.py`, `cli/utils/`, `cli/formatters/`, `cli/parser/`, `cli/router/`, `cli/runner/`) com envelope JSON ACI de 10 chaves e `schema`, e camada `app/` completa (`context.py`, `bootstrap.py`, `enums.py`, `error_handling/`, `results/`, `state/`, `commands/`, `base/{container,orchestrator,use_case}`, `registry/{actions,skills}`). Ainda não existem `src/py_sdd_toolkit/app/use_cases/`, `src/py_sdd_toolkit/services/` nem `src/py_sdd_toolkit/resources/`. O pacote usa `hatchling`, Python `>=3.11`, `pydantic>=2.0`, `pyyaml>=6.0`, `pytest`, `ruff` e `mypy --strict`.

## 2. Código Existente Relacionado
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `pyproject.toml:1-3` | `[build-system]` | Configura `hatchling` como backend de build do pacote | Controla o empacotamento do wheel, incluindo `src/py_sdd_toolkit/resources/` |
| `pyproject.toml:15-18` | `[project.dependencies]` | Declara `pydantic>=2.0` e `pyyaml>=6.0` sobre Python `>=3.11` | Base de validação fail-fast/JSON Schema (`pydantic`) e stdlib (`importlib.resources`, `tomllib`) |
| `pyproject.toml:20-22` | `[project.scripts]` | Declara entrypoints `sdd` (`main:main`) e `sdd_agent` (`main:main_agent`) | Entrypoints já ativos onde a ação `init` será exposta |
| `pyproject.toml:32-51` | `[tool.hatch...]`, `pytest`, `ruff`, `mypy` | Empacota `src/py_sdd_toolkit` e configura testes, lint (100 chars) e `mypy --strict` | Restrições determinísticas de build e qualidade da spec |
| `src/py_sdd_toolkit/main.py:10-18` | `main`, `main_agent` | Delegam diretamente a `CliRunnerFactory().create(CliMode.HUMAN/AGENT)` | Entrypoint mínimo imutável — não recebe lógica nem registro de ações |
| `src/py_sdd_toolkit/app/context.py:14-31` | `AppConfig`, `SharedContext` | Concentra `project_root`, `debug`, `state_validator`, `action_registry` e `skill_registry` | Contexto compartilhado injetado em `InitProjectContainer` |
| `src/py_sdd_toolkit/app/bootstrap.py:11-30` | `SharedContextFactory.create` | Cria `SharedContext` limpo por invocação com `ActionRegistry` e `SkillRegistry` | Ponto de registro (*wiring*) do `ActionDescriptor` da ação `init` |
| `src/py_sdd_toolkit/app/enums.py:7-20` | `ResultStatus`, `ActionActor` | Define `OK/BLOCKED/CORRUPTED/ERROR` e `AGENT/HUMAN` | Contrato de status e atores de `ExecutionResult` e `NextAction` |
| `src/py_sdd_toolkit/app/error_handling/codes.py:5-23` | `ErrorCode` | Catálogo canônico de 16 códigos de erro da aplicação | Receberá os códigos `BUNDLE_COLLISION` e `PACKAGE_NAME_REQUIRED` |
| `src/py_sdd_toolkit/app/error_handling/exceptions.py:14-90` | `ApplicationError`, `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError` | Hierarquia de exceções traduzidas automaticamente por `UseCaseErrorHandler` | Alvo de tradução das exceções de domínio em `InitProjectUseCase` |
| `src/py_sdd_toolkit/app/error_handling/models.py:7-22` | `ErrorViolation`, `ExecutionError` | DTOs imutáveis de erro estruturado com lista de violações (`rule`, `target`, `detail`) | Transportam colisões literais e candidatos de pacote em `BlockedActionError` |
| `src/py_sdd_toolkit/app/results/execution.py:30-82` | `ExecutionResult` | Modelo genérico imutável de retorno (`status`, `action`, `data`, `error`, `warnings`, `next_action`, `context`, `state`) | Retorno padrão do `InitProjectOrchestrator.execute()` |
| `src/py_sdd_toolkit/app/results/models/warning.py:7-14` | `WarningItem` | DTO imutável de aviso não bloqueante (`code`, `message`, `target`) | Transporta avisos do `init` em `ExecutionResult.warnings` |
| `src/py_sdd_toolkit/app/results/models/next_action.py:27-57` | `NextAction` | Próximo passo sugerido validado contra `ActionRegistry`/`SkillRegistry` | Sugere reexecução de `init` com `package` quando `PACKAGE_NAME_REQUIRED` |
| `src/py_sdd_toolkit/app/commands/base.py:11-33` | `BaseCommand`, `ReversibleCommand`, `IrreversibleCommand` | Contrato de comandos atômicos com `execute()` e `undo()` | Base dos comandos reversíveis de filesystem usados pelo `InitProjectUseCase` |
| `src/py_sdd_toolkit/app/base/container.py:17-27` | `BaseContainer` | Container DI base recebendo `SharedContext` e expondo `build()` | Classe base de `InitProjectContainer` |
| `src/py_sdd_toolkit/app/base/orchestrator.py:14-35` | `BaseOrchestrator` | Fábrica base de instâncias limpas de `BaseUseCase` por execução | Classe base de `InitProjectOrchestrator` |
| `src/py_sdd_toolkit/app/base/use_case/base.py:34-223` | `BaseUseCase` | Template `@final run()` com `required_states`, `_run_command()` (pilha LIFO + `rollback()`), `NextActionValidator` e `UseCaseErrorHandler` | Classe base de `InitProjectUseCase` (`required_states = (NeutralState,)`) |
| `src/py_sdd_toolkit/app/base/use_case/command_executor.py:16-93` | `CommandExecutor` | Empilha comandos executados em pilha LIFO fixa e executa `undo()` em ordem reversa na falha | Garante rollback transacional automático das escritas do `init` |
| `src/py_sdd_toolkit/app/registry/actions/models.py:19-27` | `ActionDescriptor` | Descreve ação (`action`, `description`, `input_model`, `orchestrator_factory`, `required_states`) | Registro da ação `"init"` no `ActionRegistry` |
| `src/py_sdd_toolkit/app/registry/actions/input_validator.py:16-68` | `ActionInputValidator` | Parseia JSON/mapping e valida contra `input_model` Pydantic convertendo erros em `INVALID_ARGUMENT` | Valida automaticamente payloads de `sdd init` e `sdd_agent init` |
| `src/py_sdd_toolkit/cli/parser/human.py:18-23` | `CliHumanCommandBinding` | Binding imutável (`action`, `parse_args`, `render`) para subcomandos humanos | Binding de `sdd init` (`--package`, `--no-scaffold`, `--path`) |
| `src/py_sdd_toolkit/cli/parser/agent.py:24-29` | `CliAgentCommandBinding` | Binding padrão pass-through JSON + `JsonResultFormatter(mode=AGENT)` | Atende `sdd_agent init` sem binding customizado adicional |
| `src/py_sdd_toolkit/cli/formatters/next_action.py:12-46` | `NextActionFormatter` | Converte `NextAction.params` em `--flag` (`sdd`) ou `--input '<json>'` (`sdd_agent`) | Motiva alinhamento 1:1 entre nomes de campo de `InitProjectInput` e flags CLI |
| `src/py_sdd_toolkit/cli/utils/flags.py:9-24` | `params_to_cli_flags` | Converte `snake_case` para `--kebab-case` (`package` -> `--package`, `no_scaffold` -> `--no-scaffold`) | Define convenção determinística das flags humanas de `init` |
| `src/py_sdd_toolkit/cli/router/factory.py:26-115` | `CliRouterFactory.create` | Monta `CliRouter` com `human_bindings` e `agent_bindings` | Ponto de composição dos bindings de `init` |
| `src/py_sdd_toolkit/cli/runner/factory.py:26-73` | `CliRunnerFactory._build_default_router` | Instancia `SharedContext` e chama `CliRouterFactory.create(...)` | Ponto de *wiring* dos bindings padrão da CLI |
| `src/py_sdd_toolkit/cli/router/streams/agent_stdin.py:7-23` | `AgentStdinResolver` | Resolve `--input` -> pipe não-TTY -> fallback `"{}"` | Garante `sdd_agent init` sem argumentos recebendo payload vazio `{}` |
| `AGENTS.md:1-29` | `SDD-CONFIG-START`, guardrails Git/dependências e tabela de referências | Regras operacionais do repositório (dogfooding, fora do bundle) | Referência estrutural para o arquivo universal `sdd_agents.md` |
| `CLAUDE.md` | symlink `CLAUDE.md -> AGENTS.md` | Espelha `AGENTS.md` via symlink relativo | Padrão reproduzido pelo `sdd init` |
| `.claude/skills` | symlink `skills -> ../.agents/skills` | Espelha `.agents/skills` via symlink relativo | Padrão reproduzido pelo `sdd init` |
| `.gitignore:226-227` | `.sdd/` | Ignora diretório temporário local `.sdd/` | Entrada gerenciada de forma idempotente pelo `sdd init` |
| `.agents/skills/sdd-*/SKILL.md` (12 diretórios) | 11 skills do fluxo + `sdd-create-use-case` | Skills universais SDD (11 do ciclo + utilitária universal de `use_case`) | Conjunto das 12 skills distribuíveis no bundle `resources/skills/` |
| `.agents/skills/sdd-notes-reference/` e `.agents/skills/toolkit-create-command/` | Skills internas deste repositório | Consulta às notas Second Brain e criação de comandos do toolkit | Explicitamente fora do bundle (`resources/`) |
| `docs/references/architecture_standard/` (`README.md`, `app_layer.md`, `services_modules.md`, `checklist.md`) | Padrão Arquitetural Universal | Define camadas `app/` (`BaseContainer`, `BaseOrchestrator`, `BaseUseCase`), `services/` e checklist | Documentação universal que compõe o bundle e o esqueleto gerado |
| `docs/references/code_conventions/` (8 arquivos `.md`) | Convenções de Código SDD | Define granularidade, classes, funções, DTOs Pydantic, exceções, config e `# sdd-task:` | Documentação universal que compõe o bundle |
| `docs/references/architecture.md:1-71` | Especialização Arquitetural `py-sdd-toolkit` | Especializa `app/`, `cli/`, `resources/` e `allowed_wiring_files` (fora do bundle) | Governa o dogfooding da spec e referencia contagem de `ErrorCode` |
| `docs/references/testing.md:1-64` | Convenções de Testes e Sandboxes | Define espelhamento `tests/`, alvo ~5 / teto 15, isolamento por camada e hashes SHA-256 | Fonte do núcleo universal para `testing_standard.md` (removendo acoplamentos do toolkit) |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:1` | — | Arquivo de módulo sem fixtures globais compartilhadas |
| `tests/app/error_handling/test_error_handling.py` | Suíte de `app/error_handling/` | Valida catálogo `ErrorCode`, `ExecutionError` e hierarquia `ApplicationError` |
| `tests/app/base/use_case/test_use_case.py` | Suíte de `BaseUseCase` | Valida ciclo `run()`, pilha LIFO, `rollback()`, `NextActionValidator` e `UseCaseErrorHandler` |
| `tests/app/commands/test_commands.py` | Suíte de `BaseCommand` | Valida contrato de `ReversibleCommand` e `IrreversibleCommand` |
| `tests/app/test_bootstrap.py` | Suíte de `SharedContextFactory` | Valida criação isolada de `SharedContext` por invocação |
| `tests/cli/router/test_router.py` e `tests/cli/runner/test_runner.py` | Suíte de `CliRouter` e `CliRunner` | Valida despacho dual (`sdd`, `sdd --json`, `sdd_agent`, `schema`), `CliIO` isolado e exit codes |
| `tests/test_main.py` | Suíte de `main.py` | Valida delegação mínima de `main()` e `main_agent()` para `CliRunnerFactory` |

## 4. Pontos de Atenção e Dependências de Impacto
- **Expansão de `ErrorCode` (`app/error_handling/codes.py:5-23`):** adicionar `BUNDLE_COLLISION` e `PACKAGE_NAME_REQUIRED` altera um arquivo fora de `allowed_wiring_files` (exigirá declaração explícita em `allowed_existing_files` na `TASK.md` correspondente) e exige verificar se `tests/app/error_handling/test_error_handling.py` trava a contagem exata de 16 membros do enum, além de atualizar a menção em `docs/references/architecture.md:36`.
- **Simetria de parâmetros para `NextActionFormatter` (`cli/utils/flags.py:9-24`):** `params_to_cli_flags` transforma chaves `snake_case` em `--kebab-case`. Usar campos `package`, `no_scaffold` e `path` em `InitProjectInput` garante correspondência exata com `--package`, `--no-scaffold` e `--path` no `sdd init` e no `NextAction` formatado para humano e agente.
- **Referências hardcoded a `docs/references/` em 11 das 12 skills distribuíveis:** apenas `sdd-code-discovery/SKILL.md:24` referencia documentos indiretamente via `AGENTS.md`; todas as outras 11 skills (incluindo `sdd-create-use-case/SKILL.md:6,20,21,64`) apontam diretamente para `docs/references/` e precisam ser normalizadas para `docs/sdd_references/` dentro de `src/py_sdd_toolkit/resources/skills/`.
- **Referências cruzadas internas a `docs/references/` nos documentos universais:** arquivos em `docs/references/architecture_standard/` (`README.md:7,23`, `app_layer.md:9`, `services_modules.md:20,23,24`, `checklist.md:11,12`) e `docs/references/code_conventions/` (`README.md:3`, `exceptions.md:7`, `task_isolation.md:8`) citam `docs/references/...` e precisam ser normalizados para `docs/sdd_references/...` no bundle.
- **Menções residuais à skill temporária `sdd-notes-reference` em 5 skills distribuíveis:** `sdd-breakdown/SKILL.md:21`, `sdd-ideation/SKILL.md:22`, `sdd-implementation/SKILL.md:34`, `sdd-planning/SKILL.md:19` e `sdd-workflow/SKILL.md:15` mencionam `sdd-notes-reference`, que deve ser removida das cópias empacotadas em `resources/skills/`.
- **Mistura de regras universais e específicas em `docs/references/testing.md`:** as linhas `17-24` (subdomínios específicos do toolkit) e a linha `50` (exceções `BlockedActionError`/`CorruptedStateError`/`InternalApplicationError` e envelope JSON ACI) são específicas do `py-sdd-toolkit`; ao derivar `resources/docs/sdd_references/testing_standard.md`, preservar apenas o núcleo universal (incluindo o teto atual de alvo ~5 / máximo 15 testes por task).
- **Wiring de `CliRunnerFactory` (`cli/runner/factory.py:63-73`):** `_build_default_router` atualmente chama `CliRouterFactory.create(...)` sem passar `human_bindings`; ao plugar o binding de `init`, preservar a compatibilidade com injeção de `context_factory`/`router_factory` nos testes existentes de `tests/cli/runner/test_runner.py`.
