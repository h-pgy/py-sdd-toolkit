---
spec: specs/00_proj_bootstrap/00_04_refatoracao_application
updated_at: 2026-12-29
---

# Código Relacionado: Refatoração de `app/` para `application/`

As linhas citadas são do commit `29f1a78`.

## 1. Resumo da Varredura
- Áreas inspecionadas: `src/py_sdd_toolkit/` e `tests/` inteiros, `guidelines/` e as specs `00_05` e `00_06`.
- Padrões observados: `app/` não importa `cli/`; modelos Pydantic imutáveis; quase todo `__call__` só repassa para um método privado; `Factory` e `Protocol` de implementação única em quase todo ponto de composição.
- Nenhuma ação está registrada em `src/`: o caminho depois de "Ação não registrada" só roda em teste.

## 2. Código Existente Relacionado

### 2.1 `app/`
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `src/py_sdd_toolkit/app/bootstrap.py:11` | `SharedContextFactory` | Monta o `SharedContext` com registros vazios | Vira função; é onde uma ação nova é registrada |
| `src/py_sdd_toolkit/app/context.py:14` | `AppConfig`, `SharedContext` (`:25`) | Configuração e recursos compartilhados | Fica |
| `src/py_sdd_toolkit/app/enums.py:7` | `ResultStatus`, `ActionActor` (`:17`) | Enums compartilhados | Fica |
| `src/py_sdd_toolkit/app/base/container.py:17` | `BaseContainer` | Recebe o contexto e devolve um orquestrador | Trocado por `BaseComposer` |
| `src/py_sdd_toolkit/app/base/orchestrator.py:14` | `BaseOrchestrator` | Cria um caso de uso por execução | Sai; hoje esconde o estado do `BaseUseCase` |
| `src/py_sdd_toolkit/app/base/use_case/base.py:35` | `BaseUseCase` | Valida estado, executa, desfaz e monta o resultado, inclusive o de erro | Guarda avisos e retrato do estado na instância (`:82-83`) |
| `src/py_sdd_toolkit/app/base/use_case/base.py:171` | `BaseUseCase.run` | Captura `Exception` e devolve resultado de erro | Passa a desfazer e deixar o erro subir; não pega Ctrl+C |
| `src/py_sdd_toolkit/app/base/use_case/command_executor.py:16` | `CommandExecutor` | Executa comandos e desfaz em ordem inversa | A pilha vive na instância (`:27`) |
| `src/py_sdd_toolkit/app/base/use_case/error_handler.py:18` | `UseCaseErrorHandler` | Converte exceção em `ExecutionResult` | Sai; valida a próxima ação do erro e o perde (`:56`) |
| `src/py_sdd_toolkit/app/base/use_case/next_action.py:8` | `NextActionValidator` | Confere a próxima ação nos registros | Deixa de derrubar a execução |
| `src/py_sdd_toolkit/app/base/use_case/state_validator.py:13` | `StatePreconditionValidator` | Valida o estado em duas fases | Comportamento fica |
| `src/py_sdd_toolkit/app/base/use_case/logger.py:12` | `LoggerType`, `UseCaseLoggerFactory` (`:21`) | Cria logger e troca os handlers dele | Sai |
| `src/py_sdd_toolkit/app/base/use_case/lifo_stack.py:9` | `LifoStack` | Pilha sobre `list` | Sai |
| `src/py_sdd_toolkit/app/base/use_case/ports.py:10` | `LoggerPort`, `NextActionValidatorPort` (`:19`), `SkillValidatorPort` (`:26`) | Protocolos de implementação única | Saem |
| `src/py_sdd_toolkit/app/commands/base.py:11` | `BaseCommand`, `ReversibleCommand` (`:24`), `IrreversibleCommand` (`:29`) | Passo atômico com `execute` e `undo` | `ReversibleCommand` sai |
| `src/py_sdd_toolkit/app/error_handling/exceptions.py:14` | `ApplicationError` e filhas (`:37`, `:60`, `:81`) | Hierarquia de erros | Ganha contexto, estado e avisos |
| `src/py_sdd_toolkit/app/error_handling/codes.py:5` | `ErrorCode` | Catálogo de 16 códigos | Fica |
| `src/py_sdd_toolkit/app/results/execution.py:30` | `ExecutionResult` | Resultado com a regra "ok sem erro, resto com erro" | Perde três auxiliares sem uso (`has_errors`, `has_error_code`, `violation_rules`) |
| `src/py_sdd_toolkit/app/results/factory.py:20` | `ExecutionResultFactory` | Monta resultados por status | Sai |
| `src/py_sdd_toolkit/app/results/protocol.py:18` | `ResultProtocol` | Espelha `ExecutionResult` | Sai |
| `src/py_sdd_toolkit/app/results/models/next_action.py:30` | `NextAction` | Próxima ação; "externa exige humano" | Fica como única dona da regra |
| `src/py_sdd_toolkit/app/registry/actions/models.py:20` | `ActionDescriptor` | Descreve a ação registrada | Troca a factory e perde `required_states`, que ninguém lê (`:27`) |
| `src/py_sdd_toolkit/app/registry/actions/registry.py:21` | `ActionRegistry` | Catálogo de ações | Repete "externa exige humano" em `validate_next_action` |
| `src/py_sdd_toolkit/app/registry/actions/input_validator.py:16` | `ActionInputValidator` | Valida a entrada contra o DTO | Fica |
| `src/py_sdd_toolkit/app/registry/skills/registry.py:11` | `SkillRegistry` | Catálogo de skills | Fica |
| `src/py_sdd_toolkit/app/state/base.py:13` | `AbstractState`, `NeutralState` (`:52`) | Hierarquia de estados | Fica |
| `src/py_sdd_toolkit/app/state/ports.py:10` | `StateValidatorPort` | Contrato da validação em duas fases | Fica, em `protocols.py` |

### 2.2 `cli/` e `main.py`
| Arquivo:Linha | Símbolo / Entidade | Responsabilidade Atual | Relação com a Spec |
|---|---|---|---|
| `src/py_sdd_toolkit/main.py:10` | `main`, `main_agent` (`:16`) | Entrypoints de `sdd` e `sdd_agent` | Passam a chamar `build_cli_runner()` |
| `src/py_sdd_toolkit/cli/models.py:11` | `CliMode`, `STATUS_TO_EXIT_CODE` (`:18`) | Modos e exit codes | Fica |
| `src/py_sdd_toolkit/cli/runner/runner.py:15` | `CliRunner` | Monta o router e captura o que sobra | Passa a conter o roteiro e a escolha do modo |
| `src/py_sdd_toolkit/cli/runner/factory.py:27` | `CliRunnerFactory` | Compõe o runner por modo | Vira função |
| `src/py_sdd_toolkit/cli/runner/error_handler.py:25` | `CliBootstrapErrorHandler` | Responde exceção sempre com `bootstrap` | Origem do defeito 5 |
| `src/py_sdd_toolkit/cli/router/factory.py:26` | `CliRouterFactory` | Compõe os dois modos; recebe os bindings | Sai; a entrada de bindings muda de lugar |
| `src/py_sdd_toolkit/cli/router/dispatchers/human.py:19` | `HumanModeDispatcher` | Roteiro do modo humano | Os dois roteiros viram um |
| `src/py_sdd_toolkit/cli/router/dispatchers/agent.py:22` | `AgentModeDispatcher` | Roteiro do modo agente e `schema` | Idem |
| `src/py_sdd_toolkit/cli/router/executor.py:18` | `CliActionExecutor` | Registro, binding, validação e execução | Passo comum do roteiro |
| `src/py_sdd_toolkit/cli/router/emitters/emitter.py:16` | `CliResultEmitter` | Escolhe formato e stream | Regra de `stdout` e `stderr` a preservar |
| `src/py_sdd_toolkit/cli/router/emitters/error_mapper.py:13` | `map_application_error` | `ApplicationError` em `ExecutionResult` | Base da conversão única de erro |
| `src/py_sdd_toolkit/cli/router/parsers/agent.py:16` | `AgentArgvParser` | Lê `schema`, `--schema` e `--input` | Comportamento fica |
| `src/py_sdd_toolkit/cli/router/parsers/human.py:9` | `HumanArgvParser` | Separa `--json`, ação e argumentos | Vira função |
| `src/py_sdd_toolkit/cli/router/streams/agent_stdin.py:7` | `AgentStdinResolver` | `--input`, pipe ou `{}` | Origem do defeito 6 |
| `src/py_sdd_toolkit/cli/router/streams/models.py:12` | `CliIO` | Agrupa os três streams | Fica, com os streams obrigatórios |
| `src/py_sdd_toolkit/cli/parser/human.py:18` | `CliHumanCommandBinding` | Argumentos e texto de uma ação | O padrão descarta argumentos (`:12`), defeito 7 |
| `src/py_sdd_toolkit/cli/parser/agent.py:24` | `CliAgentCommandBinding` | Payload e saída de uma ação | Fica |
| `src/py_sdd_toolkit/cli/formatters/json.py:13` | `JsonResultFormatter` | Monta o envelope de 10 chaves | Fica, lendo `ExecutionResult` |
| `src/py_sdd_toolkit/cli/formatters/human.py:12` | `HumanResultFormatter` | Monta a saída em texto | Idem |

## 3. Testes e Fixtures Existentes Relacionados
| Arquivo:Linha | Fixture / Helper / Suíte | O que Cobre Hoje |
|---|---|---|
| `tests/conftest.py:1` | vazio | Não há fixture compartilhada |
| `tests/test_main.py:31` | Suíte da `main` | Comando ausente, ação inexistente e falha na inicialização |
| `tests/cli/router/test_router.py:105` | `_EchoUseCase`, `_EchoOrchestrator` | Ação de teste, repetida em `test_dispatchers.py` |
| `tests/cli/router/test_router.py:571` | Teste de estrutura | Exige que todo `__call__` só repasse |
| `tests/cli/runner/test_runner.py:363` | Teste de estrutura | Idem |
| `tests/cli/router/dispatchers/test_dispatchers.py:261` | Suíte dos dispatchers | Leitura da entrada, `schema`, `--json` e streams por modo |
| `tests/cli/router/parsers/test_parsers.py:18` | Suíte dos parsers | `argv` dos dois modos |
| `tests/cli/formatters/test_formatters.py:274` | Envelope | As 10 chaves em cada status |
| `tests/app/base/use_case/test_use_case.py:173` | Suíte do `BaseUseCase` | Ciclo de vida, rollback, estado em duas fases e próxima ação |
| `tests/app/base/use_case/test_use_case.py:680` | Próxima ação inválida no sucesso | Fixa o comportamento do defeito 3 |
| `tests/app/base/use_case/test_use_case.py:743` | Próxima ação inválida no erro | Fixa o comportamento do defeito 2 |
| `tests/app/base/test_container.py:104`, `tests/app/base/test_orchestrator.py:38` | Contratos antigos de composição | `BaseContainer` e `BaseOrchestrator` |

## 4. Pontos de Atenção e Dependências de Impacto
- `UseCaseErrorHandler`, `map_application_error` e `CliBootstrapErrorHandler` montam resultado de erro cada um a seu modo. Hoje só o primeiro leva `context`, `state` e avisos.
- O `BaseUseCase` não tem método público para emitir aviso no sucesso. A `00_05_init_projeto/SPEC.md:167` conta com `self._warnings`, que deixa de existir.
- A `00_05` também cita `_run_command`, `ReversibleCommand`, `cli/runner/factory.py` e `CliRouterFactory` (linhas `26`, `37`, `87` e `161`).
- `_run_command` só empilha o comando depois que ele termina: o que falha no meio não é desfeito.
- Testes que procuram o texto `py_sdd_toolkit.app.` param de verificar depois do rename: `tests/app/state/test_base.py:73` e `tests/app/state/test_state_validator_port.py:220`. O de `tests/test_main.py:142` compara só o prefixo `py_sdd_toolkit.app` e continua valendo.
- Nenhum teste está travado (não há `tests.sha256` em `specs/`).
