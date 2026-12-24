---
approved: true
implemented: true
test_files:
  - path: "tests/cli/router/emitters/test_emitters.py"
    hash: "8bb91aeda47022ef73cec49035961e853fb9514898478eecf095c620bb96d937"
  - path: "tests/cli/router/test_router.py"
    hash: "f96b924c2365bfeca6e9695635a342ad665c67c55fc7dfd225d6f7ce326c22f5"
  - path: "tests/cli/formatters/test_formatters.py"
    hash: "4a9f30587f993120409a9a85f84781f12c46b19a7cbc2cdb23468dd8d70b29db"
---

# Plano de Testes — Task 17: Bugfix de Emissão de Erros na CLI Humana e Quoting de Comandos Agente (`B1`, `B4`)

- **Baseline da suíte antes da task:** 130 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/cli/test_cli_bugfixes.py` *(consolidado na Task 20: `B1` migrado para `tests/cli/router/emitters/test_emitters.py` e `tests/cli/router/test_router.py`; `B4` migrado para `tests/cli/formatters/test_formatters.py`)*
- **Total planejado:** 6 testes unitários e de integração/contrato focados (dentro do alvo de 5–7 testes da task e do teto padrão de 15).
- **Integridade preservada:** `tests/cli/test_router.py` (Task 12) e `tests/cli/test_models_and_formatters.py` (Task 11) permanecem intocados.

---

## Casos de Teste

### 1. `test_cli_result_emitter_routes_non_ok_results_to_error_formatter_and_writer`
- **Camada:** Unitário / Contrato (`B1`)
- **O que valida:** Garante que `CliResultEmitter.emit_result()` roteia resultados com `status` `BLOCKED`, `CORRUPTED` e `ERROR` exclusivamente para `error_formatter` e `error_writer` (ignorando `renderer`), mantendo o fluxo normal via `renderer`/`default_formatter` e `result_writer` para `OK`.
- **Entrada / Estado inicial:** Instância de `CliResultEmitter` configurada com `default_formatter`, `error_formatter`, `result_writer` (`StdoutWriter`) e `error_writer` (`StderrWriter`) distintos, acionada com um `renderer` customizado espião para quatro instâncias de `ExecutionResult`: `BLOCKED`, `CORRUPTED`, `ERROR` e `OK`.
- **Doubles / Fixtures / Mocks:** `CliIO` com buffers `io.StringIO` em memória (`stdout` e `stderr`), formatters fakes/espiões identificáveis para `default_formatter`, `error_formatter` e `renderer`.
- **Resultado esperado:** Para `BLOCKED`, `CORRUPTED` e `ERROR`: `exit_code` igual a `1`, `2` e `3` respectivamente, `stdout` vazio, `stderr` contendo exclusivamente a saída do `error_formatter` e zero chamadas ao `renderer` customizado e ao `default_formatter`. Para `OK`: `exit_code` igual a `0`, `stderr` vazio e `stdout` contendo a saída do `renderer` customizado.

### 2. `test_human_text_mode_writes_use_case_error_results_to_stderr_ignoring_custom_render`
- **Camada:** Integração / Contrato (`B1`)
- **O que valida:** Garante que no fluxo integrado `CliRouterFactory` / `HumanModeDispatcher` em modo humano textual (`sdd <action>` sem `--json`), um `BaseUseCase` real que retorna `ExecutionResult` em erro escreve em `stderr` via `HumanResultFormatter`, mantém `stdout` vazio e ignora `CliHumanCommandBinding.render`.
- **Entrada / Estado inicial:** `CliRouter` montado via `CliRouterFactory.create(...)` com ações registradas cujo `BaseUseCase` real dispara internamente (a) `BlockedActionError`, (b) `CorruptedStateError` e (c) `RuntimeError` inesperado (convertidos em `ExecutionResult` `BLOCKED`, `CORRUPTED` e `ERROR` por `BaseUseCase.run()`), todas com `CliHumanCommandBinding` registrando um `render` customizado espião. Despacho via `router.dispatch(CliMode.HUMAN, ["<action>"], io=cli_io)`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseUseCase` e `BaseOrchestrator`, `ActionRegistry` e `SharedContext` reais em memória, `CliIO` com `io.StringIO` em `stdout`/`stderr`, logger nulo (`LoggerType.NULL`) no `BaseUseCase` para não poluir `stderr` e `render` customizado espião.
- **Resultado esperado:** Nos três cenários (`BLOCKED`, `CORRUPTED`, `ERROR`), o `exit_code` retornado é `1`, `2` e `3` respectivamente, `stdout` permanece estritamente vazio (`""`), `stderr` contém a renderização textual do `HumanResultFormatter` (incluindo status e código/mensagem do erro) e o `render` customizado do binding nunca é invocado.

### 3. `test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors`
- **Camada:** Integração / Contrato (`B1`)
- **O que valida:** Garante que em `sdd <action> --json` e `sdd_agent <action>`, o mesmo `BaseUseCase` real retornando `BLOCKED`, `CORRUPTED` ou `ERROR` emite exatamente um envelope JSON ACI válido de 10 chaves em `stdout` e mantém `stderr` vazio, inclusive quando há `CliAgentCommandBinding` com `render` customizado.
- **Entrada / Estado inicial:** `CliRouter` montado via `CliRouterFactory.create(...)` com as mesmas três ações baseadas em `BaseUseCase` real (`BLOCKED`, `CORRUPTED`, `ERROR`), incluindo `CliAgentCommandBinding` com `render` customizado espião, despachadas em `CliMode.HUMAN` com `["<action>", "--json"]` e em `CliMode.AGENT` com `["<action>"]`.
- **Doubles / Fixtures / Mocks:** Subclasses mínimas locais de `BaseUseCase` e `BaseOrchestrator` (com `LoggerType.NULL`), `ActionRegistry` e `SharedContext` reais em memória, `CliIO` com `io.StringIO` em `stdout`/`stderr` e `render` customizado espião.
- **Resultado esperado:** Em ambos os modos e para os três status de erro: `stderr` é estritamente vazio (`""`), `stdout` contém um único objeto JSON parseável por `json.loads()` com exatamente as 10 chaves canônicas do envelope ACI (`schema_version`, `status`, `exit_code`, `command`, `context`, `state`, `data`, `warnings`, `error`, `next_action`), `exit_code` retornado e presente no JSON correspondem a `1`/`2`/`3`, `error.code` corresponde ao erro emitido e o `render` customizado do binding agente não é chamado em erro.

### 4. `test_next_action_formatter_agent_command_quotes_single_quote_safely`
- **Camada:** Unitário / Segurança (`B4`)
- **O que valida:** Garante que `NextActionFormatter` no modo `CliMode.AGENT` escapa de forma segura com `shlex.quote` parâmetros contendo apóstrofo simples `'`, preservando o round-trip exato do payload JSON.
- **Entrada / Estado inicial:** Instância de `NextActionFormatter` invocada em `CliMode.AGENT` com `NextAction` contendo parâmetros com apóstrofos simples em chaves/valores (ex.: nome com apóstrofo e múltiplos apóstrofos consecutivos).
- **Doubles / Fixtures / Mocks:** Nenhum (instâncias reais de `NextAction` e `NextActionFormatter`).
- **Resultado esperado:** `shlex.split(formatted.command)` produz exatamente a lista de 4 tokens `["sdd_agent", action, "--input", payload]` sem erro de sintaxe de shell, e `json.loads(payload)` reconstrói exatamente o dicionário original de `params`.

### 5. `test_next_action_formatter_agent_command_neutralizes_shell_metacharacters`
- **Camada:** Unitário / Segurança (`B4`)
- **O que valida:** Garante que `NextActionFormatter` no modo `CliMode.AGENT` neutraliza tentativas de injeção de shell combinando apóstrofo com metacaracteres (`$(...)`, `;`, crases, pipe, redirecionamento e variáveis `$VAR`), mantendo exatamente um único argumento após `--input`.
- **Entrada / Estado inicial:** Instância de `NextActionFormatter` invocada em `CliMode.AGENT` com `NextAction` cujos `params` incluem payload adversário contendo `'`, `$(whoami)`, `;`, crases e `$HOME`.
- **Doubles / Fixtures / Mocks:** Nenhum (instâncias reais de `NextAction` e `NextActionFormatter`).
- **Resultado esperado:** O comando formatado corresponde exatamente ao uso de `shlex.quote(payload)` após `--input`, `shlex.split(formatted.command)` resulta em exatamente 4 tokens (`["sdd_agent", action, "--input", payload]`, sem separação de comandos extras) e `json.loads(payload)` preserva integralmente os valores literais originais.

### 6. `test_next_action_formatter_agent_command_preserves_canonical_format_for_plain_payloads`
- **Camada:** Unitário / Contrato (`B4`)
- **O que valida:** Garante retrocompatibilidade exata do formato canônico de `NextActionFormatter` no modo `CliMode.AGENT` para payloads sem caracteres especiais e para ações sem parâmetros.
- **Entrada / Estado inicial:** Duas instâncias de `NextAction` formatadas em `CliMode.AGENT`: (a) com `params` simples sem apóstrofos nem metacaracteres especiais (ex.: strings alfanuméricas e inteiros); (b) com `params` vazio.
- **Doubles / Fixtures / Mocks:** Nenhum (instâncias reais de `NextAction` e `NextActionFormatter`).
- **Resultado esperado:** Para (a), `formatted.command` preserva exatamente o formato canônico `sdd_agent <action> --input '{...}'` com chaves JSON ordenadas e round-trip válido via `shlex.split` e `json.loads`; para (b), `formatted.command` retorna exatamente `sdd_agent <action>`.
