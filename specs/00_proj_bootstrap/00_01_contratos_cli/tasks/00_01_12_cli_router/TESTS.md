---
approved: true
implemented: true
test_files:
  - path: "tests/cli/router/streams/test_streams.py"
    hash: "f43ee375c5ada8b8fb8b2cba7ba37b7af60e007c32118df8451350b6cd48f6ea"
  - path: "tests/cli/router/parsers/test_parsers.py"
    hash: "0b65821c4c58f26633c8a90dbb8aef158fa4e80e06c810921d0c2b4ac0805ceb"
  - path: "tests/cli/router/emitters/test_emitters.py"
    hash: "8bb91aeda47022ef73cec49035961e853fb9514898478eecf095c620bb96d937"
  - path: "tests/cli/router/dispatchers/test_dispatchers.py"
    hash: "3190c02ea7b7037b64355bf95a6ade810358abcae4d542b8fadfc08fd622c3ab"
  - path: "tests/cli/router/test_router.py"
    hash: "f96b924c2365bfeca6e9695635a342ad665c67c55fc7dfd225d6f7ce326c22f5"
---

# Plano de Testes — Task 12: Roteador CLI Dual por Composição (`cli/router/`)

- **Baseline da suíte antes da task:** 90 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/cli/test_router.py` *(reorganizado na Task 20: dividido em `tests/cli/router/streams/test_streams.py`, `tests/cli/router/parsers/test_parsers.py`, `tests/cli/router/emitters/test_emitters.py`, `tests/cli/router/dispatchers/test_dispatchers.py` e `tests/cli/router/test_router.py`, com `emitters` e `router` consolidando também `B1` da Task 17)*
- **Total planejado:** 17 testes unitários/contrato/arquitetura (teto de 10 testes ampliado mediante autorização explícita do usuário em razão da abrangência dos submódulos de `cli/router/`).

---

## Casos de Teste

### 1. `test_cli_io_defaults_and_null_objects_isolate_streams`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `NullStdin`, `NullOutputStream` e os defaults de `CliIO` operam de forma segura, imutável e completamente isolada de `sys.stdin`, `sys.stdout` e `sys.stderr`.
- **Entrada / Estado inicial:** Instâncias de `NullStdin`, `NullOutputStream`, duas instâncias padrão de `CliIO()` e tentativa de reatribuição de atributo em `CliIO`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `NullStdin.read()` e `NullStdin.read(16)` retornam `""` com `isatty() is True`; `NullOutputStream.write("abc")` retorna `3`; `CliIO()` instancia novos `NullStdin` e `NullOutputStream` distintos por chamada; tentativa de mutação em `CliIO` lança `dataclasses.FrozenInstanceError`.

### 2. `test_stdin_resolvers_passthrough_and_agent_precedence`
- **Camada:** Unitário
- **O que valida:** Garante que `PassthroughStdinResolver` atua como função identidade sem consumir `stdin` e que `AgentStdinResolver` respeita a precedência `--input` -> pipe não-TTY -> `"{}"`.
- **Entrada / Estado inicial:** Invocação de `PassthroughStdinResolver` com tupla de argumentos e `stdin` sentinela; invocações de `AgentStdinResolver` com: (a) `raw_input` explícito não-nulo (inclusive string JSON e string vazia `""`) combinado com `stdin` sentinela; (b) `raw_input=None` com pipe não-TTY contendo JSON válido; (c) `raw_input=None` com pipe não-TTY vazio ou apenas espaços; (d) `raw_input=None` com `stdin` TTY (`NullStdin`).
- **Doubles / Fixtures / Mocks:** Fakes locais implementando `StdinPort` (um sentinela que falha se `read`/`isatty` forem chamados e outro configurável com conteúdo e `isatty=False`).
- **Resultado esperado:** `PassthroughStdinResolver` retorna a mesma tupla sem acionar o `stdin`; `AgentStdinResolver` retorna o `raw_input` exato em (a) sem acionar `stdin`, retorna o conteúdo lido do pipe em (b) e retorna `"{}"` em (c) e (d).

### 3. `test_stream_writers_route_output_to_stdout_stderr_or_noop`
- **Camada:** Unitário
- **O que valida:** Garante que `StdoutWriter`, `StderrWriter` e `NoOpOutputWriter` roteiam payloads explicitamente para `io.stdout`, `io.stderr` ou descarte silencioso sem vazamento cruzado entre streams.
- **Entrada / Estado inicial:** Instância de `CliIO` configurada com buffers em memória (`io.StringIO`) para `stdout` e `stderr`, acionada separadamente por `StdoutWriter`, `StderrWriter` e `NoOpOutputWriter` com payloads de texto.
- **Doubles / Fixtures / Mocks:** Buffers `io.StringIO` embutidos em `CliIO`.
- **Resultado esperado:** `StdoutWriter` escreve a linha com quebra final (`"<payload>\n"`) apenas em `io.stdout` mantendo `io.stderr` vazio; `StderrWriter` escreve a linha apenas em `io.stderr` mantendo `io.stdout` vazio; `NoOpOutputWriter` não escreve em nenhum dos dois buffers.

### 4. `test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position`
- **Camada:** Unitário
- **O que valida:** Garante que `HumanArgvParser` produz `HumanInvocation` imutável extraindo a flag `--json` em qualquer posição, a ação opcional e a tupla de argumentos restantes.
- **Entrada / Estado inicial:** Sequências `argv`: vazia `[]`, apenas `["--json"]`, `["--json", "status", "--all"]`, `["status", "--all", "--json"]`, `["status", "--json", "--all", "extra"]` e `["status", "--all"]`, além de tentativa de mutação em `HumanInvocation`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Para `[]` retorna `action=None, args=(), as_json=False`; para `["--json"]` retorna `action=None, args=(), as_json=True`; para todas as variações com `"status"` e `--json` retorna `action="status"`, `as_json=True` e `args` sem `--json` na ordem original; sem `--json` retorna `as_json=False`; mutação em `HumanInvocation` lança `FrozenInstanceError`.

### 5. `test_agent_argv_parser_parses_schema_and_action_invocations`
- **Camada:** Unitário
- **O que valida:** Garante que `AgentArgvParser` reconhece as duas sintaxes de consulta de schema (`schema <action>` e `<action> --schema`) e as invocações de ação com ou sem `--input`, retornando modelos imutáveis.
- **Entrada / Estado inicial:** Sequências `argv`: `["schema", "demo"]`, `["demo", "--schema"]`, `["demo"]` e `["demo", "--input", '{"name": "ok"}']`, além de tentativa de mutação em `AgentSchemaRequest` e `AgentActionInvocation`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** As duas primeiras retornam `AgentSchemaRequest(action="demo")`; `["demo"]` retorna `AgentActionInvocation(action="demo", raw_input=None)`; `["demo", "--input", '{"name": "ok"}']` retorna `AgentActionInvocation(action="demo", raw_input='{"name": "ok"}')`; tentativas de mutação lançam `FrozenInstanceError`.

### 6. `test_agent_argv_parser_rejects_invalid_invocations_and_flags`
- **Camada:** Unitário
- **O que valida:** Garante que `AgentArgvParser` rejeita argumentos faltantes, flags desconhecidas, opções duplicadas ou combinações inválidas lançando `BlockedActionError(INVALID_ARGUMENT)`.
- **Entrada / Estado inicial:** Sequências inválidas: `[]`, `["schema"]`, `["schema", "demo", "extra"]`, `["--schema"]`, `["demo", "--schema", "--input", "{}"]`, `["demo", "--input"]`, `["demo", "--input", "{}", "--input", "{}"]`, `["demo", "--desconhecida"]`, `["demo", "posicional_extra"]` e `["--flag", "demo"]`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todas as invocações inválidas lançam `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT` e `status == ResultStatus.BLOCKED`.

### 7. `test_map_application_error_preserves_status_metadata_and_next_action`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `map_application_error` traduz cada subclasse de `ApplicationError` para o `ExecutionResult` correspondente preservando `status`, `code`, `message`, `violations`, `log_path` e `next_action`.
- **Entrada / Estado inicial:** Três exceções distintas: `BlockedActionError` (com `ErrorViolation`, `log_path` e `NextAction`), `CorruptedStateError` (com `ErrorViolation` e `NextAction`) e `InternalApplicationError` (com `log_path`), traduzidas para uma ação nominal `"demo"`.
- **Doubles / Fixtures / Mocks:** `ErrorViolation`, `NextAction`, `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` reais de `app/`.
- **Resultado esperado:** Retorna `ExecutionResult` com `action == "demo"` e `status` igual a `ResultStatus.BLOCKED`, `ResultStatus.CORRUPTED` e `ResultStatus.ERROR`, respectivamente, preservando integralmente `error.code`, `error.message`, `error.violations`, `error.log_path` e `next_action`.

### 8. `test_cli_result_emitter_composes_formatters_writers_and_renderer_override`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliResultEmitter` compõe `default_formatter`, `error_formatter`, `result_writer` e `error_writer`, honra `renderer` explícito em `emit_result` e retorna o `exit_code` de cada `ResultStatus`.
- **Entrada / Estado inicial:** Instância de `CliResultEmitter` com formatters fake distinguíveis, `StdoutWriter` para resultados e `StderrWriter` para erros; chamadas a `emit_result` (sem `renderer` e com `renderer` customizado) e a `emit_error` com `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError`.
- **Doubles / Fixtures / Mocks:** `CliIO` com `io.StringIO`, formatters fake implementando `ResultFormatterProtocol`, `ExecutionResultFactory` e subclasses reais de `ApplicationError`.
- **Resultado esperado:** Sem `renderer`, usa `default_formatter` e escreve via `result_writer` retornando `0`; com `renderer`, usa o `renderer` injetado; em `emit_error`, formata via `error_formatter`, escreve via `error_writer` e retorna `1`, `2` e `3` respectivamente.

### 9. `test_cli_action_executor_runs_pipeline_exposes_schema_and_propagates_errors`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliActionExecutor` executa o pipeline comum (`ActionRegistry -> binding.parse_args -> ActionInputValidator -> orchestrator_factory(context).execute`), expõe `input_schema` e propaga erros sem chamar o orquestrador em falhas de lookup ou validação.
- **Entrada / Estado inicial:** `SharedContext` real, `ActionRegistry` contendo uma ação `"demo"` com `InputDTO` Pydantic tipado e orquestrador fake que registra recebimento do contexto e do `InputDTO`; execuções com payload válido, com `input_validator` customizado, consulta de `input_schema("demo")`, ação inexistente e payload JSON/schema inválido.
- **Doubles / Fixtures / Mocks:** `SharedContext`, `AppConfig`, `ActionRegistry`, `ActionDescriptor`, subclasse local de `BaseModel` e subclasse fake de `BaseOrchestrator` / `BaseUseCase`.
- **Resultado esperado:** No fluxo válido, retorna o `ExecutionResult` do orquestrador recebendo o `SharedContext` e o `InputDTO` validado; `input_schema("demo")` retorna o JSON Schema do modelo; ação ausente lança `ActionNotFoundError` e payload inválido lança `BlockedActionError(INVALID_ARGUMENT)` com violações sem invocar o orquestrador.

### 10. `test_human_mode_dispatcher_executes_with_custom_and_default_bindings`
- **Camada:** Contrato
- **O que valida:** Garante que `HumanModeDispatcher` em modo texto resolve bindings customizados e fallback padrão, usa `PassthroughStdinResolver` sem ler `io.stdin`, renderiza via `binding.render` em `io.stdout` e retorna o `exit_code` esperado.
- **Entrada / Estado inicial:** `HumanModeDispatcher` configurado com duas ações no `ActionRegistry` (uma com `CliHumanCommandBinding` customizado contendo `parse_args` e `render` próprios e outra sem binding registrado), `CliIO` com `stdin` sentinela e buffers `io.StringIO`.
- **Doubles / Fixtures / Mocks:** `CliActionExecutor` com `ActionRegistry` e orquestrador fake, `CliHumanCommandBinding` customizado, `stdin` sentinela e `io.StringIO`.
- **Resultado esperado:** Para a ação com binding customizado, `parse_args` converte os argumentos da CLI, `render` customizado escreve em `io.stdout` sem tocar `io.stdin` e retorna `0`; para a ação sem binding explícito, usa `CliHumanCommandBinding(action=...)` padrão (`HumanResultFormatter`) escrevendo em `io.stdout` com `io.stderr` vazio e retornando `0`.

### 11. `test_human_mode_dispatcher_supports_json_mode_and_error_streams`
- **Camada:** Contrato
- **O que valida:** Garante que `HumanModeDispatcher` trata `--json` em qualquer posição (inclusive sem subcomando) emitindo envelope JSON canônico em `io.stdout`, e roteia `ApplicationError` (`BLOCKED`, `CORRUPTED`, `ERROR`) para `io.stderr` (modo texto) ou `io.stdout` (modo `--json`) preservando `exit_code`.
- **Entrada / Estado inicial:** Invocações em `HumanModeDispatcher`: (a) `["--json", "demo"]` e `["demo", "--json"]` sobre ação com `binding.render` customizado e `NextAction`; (b) `[]` e `["--json"]` (subcomando ausente); (c) ações que levantam `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError` com e sem `--json`.
- **Doubles / Fixtures / Mocks:** `CliActionExecutor` com `ActionRegistry`, orquestradores fake retornando resultado com `NextAction` ou lançando subclasses de `ApplicationError`, `CliIO` com `io.StringIO`.
- **Resultado esperado:** Em (a), ignora o `binding.render` textual e emite exclusivamente JSON válido de 10 chaves em `io.stdout` (com `next_action` em formato `sdd ...`) e `io.stderr` vazio com `exit_code == 0`; em (b), usa `action == "cli"` e retorna `1` (`HumanResultFormatter` em `stderr` para `[]` e envelope JSON `INVALID_ARGUMENT` em `stdout` para `["--json"]`); em (c), preserva códigos `1`, `2` e `3` com saída textual em `stderr` (sem `--json`) ou JSON válido em `stdout` (com `--json`).

### 12. `test_agent_mode_dispatcher_serves_input_schema_in_both_syntaxes`
- **Camada:** Contrato
- **O que valida:** Garante que `AgentModeDispatcher` responde a `schema <action>` e `<action> --schema` com envelope JSON de sucesso contendo o JSON Schema da ação e trata consulta de ação inexistente como erro JSON em `io.stdout`.
- **Entrada / Estado inicial:** Invocações `["schema", "demo"]`, `["demo", "--schema"]` e `["schema", "inexistente"]` em `AgentModeDispatcher` com ação `"demo"` registrada.
- **Doubles / Fixtures / Mocks:** `CliActionExecutor` com `ActionRegistry` e `InputDTO` Pydantic real, `CliIO` com `io.StringIO`.
- **Resultado esperado:** Para `"demo"`, ambas as sintaxes retornam `exit_code == 0`, `io.stderr == ""` e um único JSON válido em `io.stdout` com `status == "ok"`, `command == "demo"` e `data == {"action": "demo", "json_schema": <schema esperado>}`; para `"inexistente"`, retorna `exit_code == 1`, `io.stderr == ""` e JSON com `status == "blocked"`, `command == "inexistente"` e `error.code == "INVALID_ARGUMENT"`.

### 13. `test_agent_mode_dispatcher_executes_from_flag_stdin_and_default_payload`
- **Camada:** Contrato
- **O que valida:** Garante que `AgentModeDispatcher` executa comandos recebendo entrada via `--input`, via pipe não-TTY em `io.stdin` ou via fallback `"{}"` com `NullStdin`/TTY sem bloquear, suportando bindings customizados e padrão.
- **Entrada / Estado inicial:** Invocações em `AgentModeDispatcher` para ação com campos opcionais/defaults: (a) `["demo", "--input", '{"name": "flag"}']`; (b) `["demo"]` com pipe não-TTY contendo `'{"name": "pipe"}'`; (c) `["demo"]` com `NullStdin` (TTY); (d) ação com `CliAgentCommandBinding` customizado.
- **Doubles / Fixtures / Mocks:** `CliActionExecutor` com `ActionRegistry` e orquestrador fake, `CliAgentCommandBinding` customizado, `StdinPort` fake não-TTY, `NullStdin` e `io.StringIO`.
- **Resultado esperado:** Todas retornam `exit_code == 0`, `io.stderr == ""` e exatamente um único objeto JSON válido em `io.stdout` parseável por `json.loads()` refletindo os valores resolvidos de `--input`, pipe, fallback `"{}"` e binding customizado.

### 14. `test_agent_mode_dispatcher_maps_all_application_errors_to_json_stdout`
- **Camada:** Contrato
- **O que valida:** Garante que no modo `CliMode.AGENT` erros de argumentos/flags, ação inexistente, JSON/schema inválido e qualquer `ApplicationError` (`BLOCKED`, `CORRUPTED`, `ERROR`) emitem envelope JSON válido exclusivamente em `io.stdout` com `exit_code` correspondente e `io.stderr` vazio.
- **Entrada / Estado inicial:** Invocações em `AgentModeDispatcher`: (a) flag inválida `["demo", "--flag-ruim"]` (erro no parse de `argv`); (b) ação inexistente `["nao_existe"]`; (c) JSON malformado `["demo", "--input", "{invalido"]` e violação de campo do `InputDTO`; (d) ações que levantam `CorruptedStateError` e `InternalApplicationError`.
- **Doubles / Fixtures / Mocks:** `CliActionExecutor` com `ActionRegistry` e orquestradores fake, `CliIO` com `io.StringIO`.
- **Resultado esperado:** Em (a), retorna `1` com `command == "agent"`, `status == "blocked"` e `error.code == "INVALID_ARGUMENT"`; em (b) e (c), retorna `1` com `command == "nao_existe"`/`"demo"`, `status == "blocked"`, `error.code == "INVALID_ARGUMENT"` e `violations` preenchidas em (c); em (d), retorna `2` (`status == "corrupted"`) e `3` (`status == "error"`); em todos os casos `io.stderr == ""` e `io.stdout` contém exatamente um único objeto JSON válido de 10 chaves.

### 15. `test_cli_router_dispatches_by_registry_supports_custom_dispatcher_and_rejects_unknown_mode`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliRouter` opera puramente por composição sobre `Mapping[CliMode, CliModeDispatcherProtocol]`, copia defensivamente o registry, injeta `CliIO()` default quando `io=None` e rejeita modo não registrado com `BlockedActionError(INVALID_ARGUMENT)`.
- **Entrada / Estado inicial:** Instância de `CliRouter` inicializada com dicionário contendo apenas um dispatcher fake para `CliMode.HUMAN`, seguida de mutação externa do dicionário original; chamadas a `dispatch(CliMode.HUMAN, ["status"])` (com `io=None` e com `io` explícito) e `dispatch(CliMode.AGENT, ["status"])`.
- **Doubles / Fixtures / Mocks:** Dispatcher fake local implementando `CliModeDispatcherProtocol`.
- **Resultado esperado:** A chamada com `io=None` invoca o dispatcher fake recebendo `CliIO` com `NullStdin`/`NullOutputStream` e retorna o código devolvido pelo dispatcher; a mutação do dicionário externo não afeta o roteador; `dispatch(CliMode.AGENT, ...)` lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT`.

### 16. `test_cli_router_factory_wires_shared_registry_across_human_and_agent_modes`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que `CliRouterFactory.create(...)` monta o grafo padrão completo de `CliRouter` compartilhando o mesmo `SharedContext` e `ActionRegistry` entre os modos `HUMAN` (texto e `--json`) e `AGENT` (execução e `schema`), respeitando bindings e validador opcionais.
- **Entrada / Estado inicial:** `CliRouter` criado via `CliRouterFactory.create(context=..., action_registry=..., human_bindings=..., agent_bindings=...)` sobre uma mesma ação `"echo"` registrada, despachada em sequência via `CliMode.HUMAN` (texto e `--json`) e `CliMode.AGENT` (`--input` e `schema`), cada uma com `CliIO` isolado em memória.
- **Doubles / Fixtures / Mocks:** `SharedContext`, `ActionRegistry`, orquestrador/use case fake local, `CliHumanCommandBinding`, `CliAgentCommandBinding` e `CliIO` com `io.StringIO`.
- **Resultado esperado:** Todas as 4 invocações retornam `exit_code == 0` sobre o mesmo registro e contexto, produzindo saída humana no modo `HUMAN`, envelope JSON com `next_action` humano em `HUMAN --json`, envelope JSON de agente em `AGENT` e JSON Schema em `AGENT schema`, sem efeitos colaterais globais.

### 17. `test_cli_router_protocols_inheritance_thin_call_and_facade_boundaries`
- **Camada:** Contrato / Arquitetura
- **O que valida:** Garante herança explícita dos protocolos com `@abstractmethod`, ausência de lógica de negócio no corpo de `__call__` em todos os callables de `cli/router/`, reexportação completa nas fachadas públicas (`cli` e `cli/router/**`) e respeito às fronteiras arquiteturais (sem imports de `services/` nem `sys`).
- **Entrada / Estado inicial:** Inspeção via `issubclass` e `__isabstractmethod__` dos protocolos e implementações concretas de `cli/router/`, análise estática via `ast` de todos os métodos `__call__` e imports em `src/py_sdd_toolkit/cli/router/**/*.py`, e comparação por identidade (`is`) de todos os símbolos declarados em `__all__` das fachadas `cli`, `cli.router`, `cli.router.streams`, `cli.router.parsers`, `cli.router.emitters` e `cli.router.dispatchers`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todos os protocolos de `ports.py` e `streams/ports.py` possuem `@abstractmethod` em seus métodos e todas as 10 classes concretas herdam explicitamente do respectivo protocolo; nenhum `__call__` em `cli/router/` contém instruções de controle de fluxo (`If`, `For`, `While`, `Try`, `Match`); todos os símbolos de `__all__` correspondem por identidade aos módulos canônicos; nenhum arquivo sob `src/py_sdd_toolkit/cli/router/` importa `py_sdd_toolkit.services` ou `sys`.
