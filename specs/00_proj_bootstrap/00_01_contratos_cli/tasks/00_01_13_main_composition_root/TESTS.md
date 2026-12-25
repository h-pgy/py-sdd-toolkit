---
approved: true
implemented: true
test_files:
  - path: "tests/app/test_bootstrap.py"
    hash: "7d1f00989f89762a3ee3fb07b2d08546ab494721c049ccb71b78835666b3e051"
  - path: "tests/cli/runner/test_runner.py"
    hash: "f5f4193bbc25755fbb42c0756c03e4a80f19c7ba295ea77da668951c7cc71e00"
  - path: "tests/test_main.py"
    hash: "33f908b5b6511687a3277be589cbc1c1773d5762dfccbf8c8b1f1263a4a47f1e"
---

# Plano de Testes — Task 13: Bootstrap de Aplicação (`app/bootstrap.py`), Runner CLI (`cli/runner/`) e Entrypoint Mínimo (`main.py`)

- **Baseline da suíte antes da task:** 107 testes passando (`uv run pytest -q --tb=short --no-header` retornou exit code `0`, 100% verde).
- **Arquivo de teste alvo:** `tests/test_main.py` *(reorganizado na Task 20 / `R3`: dividido em `tests/app/test_bootstrap.py`, `tests/cli/runner/test_runner.py` e `tests/test_main.py`)*
- **Total planejado:** 16 testes unitários/integração/contrato/arquitetura (teto padrão de 15 ampliado para 16 mediante autorização explícita do usuário para evitar testes inchados).

---

## Casos de Teste

### 1. `test_shared_context_factory_creates_isolated_context_per_invocation`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `SharedContextFactory.create(...)` instancia novos `AppConfig`, `ActionRegistry`, `SkillRegistry` e `SharedContext` por chamada, respeitando `project_root` e `debug` sem compartilhar estado global mutável.
- **Entrada / Estado inicial:** Duas invocações padrão de `SharedContextFactory.create()`, registro de uma skill no primeiro contexto e uma terceira invocação com `project_root=tmp_path` e `debug=True`.
- **Doubles / Fixtures / Mocks:** Fixture `tmp_path` do `pytest` e `SkillDescriptor` real.
- **Resultado esperado:** As chamadas padrão usam `Path.cwd()`, `debug=False`, `state_validator=None` e instâncias distintas de `SharedContext`/`ActionRegistry`/`SkillRegistry` sem vazamento de estado entre si; a terceira chamada reflete `project_root == tmp_path` e `debug is True`.

### 2. `test_build_human_io_and_build_agent_io_bind_process_streams`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `build_human_io()` e `build_agent_io()` conectam corretamente os streams do processo no `CliIO` de cada modo.
- **Entrada / Estado inicial:** Invocação de `build_human_io()` e `build_agent_io()` com `sys.stdin`, `sys.stdout` e `sys.stderr` substituídos por buffers em memória.
- **Doubles / Fixtures / Mocks:** Fixture `monkeypatch` com instâncias `io.StringIO` em `sys.stdin`, `sys.stdout` e `sys.stderr`.
- **Resultado esperado:** `build_human_io()` retorna `CliIO` com `stdout is sys.stdout`, `stderr is sys.stderr` e `stdin` sendo instância de `NullStdin`; `build_agent_io()` retorna `CliIO` com `stdin is sys.stdin`, `stdout is sys.stdout` e `stderr is sys.stderr`.

### 3. `test_cli_mode_spec_and_default_mode_specs_are_immutable`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliModeSpec` e `DEFAULT_MODE_SPECS` são imutáveis e declaram as especificações corretas para `CliMode.HUMAN` e `CliMode.AGENT`.
- **Entrada / Estado inicial:** Inspeção de `DEFAULT_MODE_SPECS` e tentativas de mutação em uma instância de `CliModeSpec` e no mapeamento `DEFAULT_MODE_SPECS`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `DEFAULT_MODE_SPECS[CliMode.HUMAN]` possui `io_factory is build_human_io` e `force_json_errors is False`; `DEFAULT_MODE_SPECS[CliMode.AGENT]` possui `io_factory is build_agent_io` e `force_json_errors is True`; tentativas de mutação lançam `FrozenInstanceError` em `CliModeSpec` e `TypeError` em `DEFAULT_MODE_SPECS`.

### 4. `test_bootstrap_error_handler_emits_json_stdout_and_traceback_stderr`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliBootstrapErrorHandler`, nos modos `CliMode.AGENT` ou `CliMode.HUMAN` com `as_json=True`, escreve o traceback técnico em `io.stderr`, emite envelope JSON ACI válido em `io.stdout` e retorna `exit_code == 3`.
- **Entrada / Estado inicial:** Exceção `RuntimeError("falha inesperada")` capturada (com traceback real) passada a `CliBootstrapErrorHandler` em `(mode=CliMode.AGENT, as_json=False)` e `(mode=CliMode.HUMAN, as_json=True)`.
- **Doubles / Fixtures / Mocks:** `CliIO` com buffers `io.StringIO` em `stdout` e `stderr`.
- **Resultado esperado:** Ambos os casos retornam `3`, escrevem o traceback (`Traceback` e `"falha inesperada"`) em `io.stderr` e emitem exatamente um objeto JSON válido de 10 chaves em `io.stdout` com `status == "error"`, `exit_code == 3`, `command == "bootstrap"`, `error.code == "INTERNAL_ERROR"` e `error.message == "falha inesperada"`.

### 5. `test_bootstrap_error_handler_emits_human_error_in_stderr_for_text_mode`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliBootstrapErrorHandler`, em modo humano textual (`CliMode.HUMAN`, `as_json=False`), escreve traceback e saída humana exclusivamente em `io.stderr` mantendo `io.stdout` vazio, e respeita writers/formatter injetados.
- **Entrada / Estado inicial:** Exceção `RuntimeError("falha textual")` passada primeiro ao handler padrão (`as_json=False`) e depois a um handler com `stderr_writer` e `human_formatter` customizados.
- **Doubles / Fixtures / Mocks:** `CliIO` com `io.StringIO`, writer e `ResultFormatterProtocol` fakes.
- **Resultado esperado:** Retorna `3`, mantém `io.stdout == ""`, escreve o traceback e a saída formatada em `io.stderr` (tanto no handler padrão com `HumanResultFormatter` quanto com os colaboradores injetados).

### 6. `test_cli_runner_resolves_argv_and_dispatches_with_fresh_io_and_router`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliRunner` resolve `sys.argv[1:]` quando `argv is None`, instancia `io` e `router` novos a cada invocação e delega `router.dispatch(mode, args, io=io)`.
- **Entrada / Estado inicial:** `CliRunner` configurado com `io_factory` e `router_factory` registrando cada instância criada; duas invocações consecutivas: uma com `argv=["status"]` explícito e outra com `argv=None` sob `sys.argv = ["sdd", "status", "--all"]`.
- **Doubles / Fixtures / Mocks:** `monkeypatch` em `sys.argv`, `router` stub registrando `(mode, args, io)` e `error_handler` fake.
- **Resultado esperado:** A primeira chamada despacha `["status"]`, a segunda resolve `["status", "--all"]`, ambas retornam o `exit_code` devolvido pelo router, recebem instâncias distintas de `io` e `router` entre si e nunca acionam `error_handler`.

### 7. `test_cli_runner_forwards_bootstrap_and_dispatch_exceptions_to_error_handler`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliRunner` captura exceções inesperadas tanto na criação do router (bootstrap) quanto no despacho, repassando ao `error_handler` com o valor correto de `as_json`.
- **Entrada / Estado inicial:** Três execuções: (a) `router_factory` lançando `RuntimeError` em `HUMAN` com `["status"]`; (b) `router_factory` lançando `RuntimeError` em `HUMAN` com `["status", "--json"]`; (c) `router.dispatch` lançando `RuntimeError` em `AGENT` com `force_json_errors=True` e `["status"]`.
- **Doubles / Fixtures / Mocks:** `router_factory` que falha, `router` stub que falha em `dispatch`, `io_factory` e `error_handler` espião retornando `3`.
- **Resultado esperado:** Todas retornam `3` e invocam `error_handler` com a exceção capturada, `mode`, `io` da invocação e `as_json` igual a `False` em (a) e `True` em (b) e (c).

### 8. `test_cli_runner_factory_creates_default_runners_and_supports_custom_mode_specs`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliRunnerFactory` cria runners para os modos padrão (`HUMAN` e `AGENT`), copia defensivamente `mode_specs` em um mapeamento imutável e permite extensão OCP via injeção de `mode_specs`, `router_factory` e `error_handler`.
- **Entrada / Estado inicial:** Fábrica padrão criando runners para `HUMAN` e `AGENT`; fábrica customizada inicializada com dicionário `mode_specs` próprio (mutado externamente após construção), `router_factory` e `error_handler` injetados.
- **Doubles / Fixtures / Mocks:** `CliModeSpec`, `CliIO`, `router` stub e `error_handler` fake.
- **Resultado esperado:** A fábrica padrão retorna instâncias de `CliRunnerProtocol`; na fábrica customizada, a mutação externa do dicionário não altera o registry interno e o runner criado executa com os colaboradores injetados.

### 9. `test_cli_runner_factory_rejects_unregistered_mode_with_blocked_error`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que `CliRunnerFactory.create(mode)` rejeita modos não registrados no `mode_specs` com `BlockedActionError(INVALID_ARGUMENT)`.
- **Entrada / Estado inicial:** `CliRunnerFactory` inicializada com `mode_specs={CliMode.HUMAN: DEFAULT_MODE_SPECS[CliMode.HUMAN]}` chamada com `create(CliMode.AGENT)`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Lança `BlockedActionError` com `code == ErrorCode.INVALID_ARGUMENT` e `status == ResultStatus.BLOCKED`.

### 10. `test_cli_runner_factory_fails_when_custom_context_omits_action_registry`
- **Camada:** Unitário / Contrato
- **O que valida:** Garante que o construtor padrão de router de `CliRunnerFactory` falha explicitamente com `InternalApplicationError` quando um `context_factory` customizado retorna `SharedContext` com `action_registry=None`.
- **Entrada / Estado inicial:** `CliRunnerFactory` inicializada com `context_factory` retornando `SharedContext(config=AppConfig(project_root=tmp_path), action_registry=None)` e `error_handler` espião que registra a exceção recebida.
- **Doubles / Fixtures / Mocks:** Fixture `tmp_path`, `SharedContext` real com `action_registry=None` e `error_handler` espião.
- **Resultado esperado:** Ao invocar o runner criado, `error_handler` recebe uma instância de `InternalApplicationError` (`code == ErrorCode.INTERNAL_ERROR`) mencionando `ActionRegistry` e retorna `3`.

### 11. `test_main_human_text_mode_writes_error_to_stderr`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que `main([])` (`sdd` em modo humano textual) executa ponta a ponta via `CliRunnerFactory`, mantém `stdout` vazio e emite erro formatado em `stderr` com `exit_code == 1`.
- **Entrada / Estado inicial:** Chamada `main([])` com `sys.stdout` e `sys.stderr` redirecionados para buffers `io.StringIO`.
- **Doubles / Fixtures / Mocks:** Fixture `monkeypatch` substituindo `sys.stdout` e `sys.stderr`.
- **Resultado esperado:** Retorna `1`, `stdout` está completamente vazio e `stderr` contém saída legível indicando erro de argumento (`INVALID_ARGUMENT`).

### 12. `test_main_human_json_mode_and_sys_argv_fallback_emit_json_stdout`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que `main(["--json"])` e `main(None)` (lendo `sys.argv[1:]`) emitem envelope JSON ACI válido exclusivamente em `stdout` com `stderr` vazio e `exit_code == 1`.
- **Entrada / Estado inicial:** Chamada `main(["--json"])` e chamada `main(None)` com `sys.argv = ["sdd", "--json"]`, ambas com `sys.stdout` e `sys.stderr` redirecionados.
- **Doubles / Fixtures / Mocks:** Fixture `monkeypatch` em `sys.argv`, `sys.stdout` e `sys.stderr`.
- **Resultado esperado:** Ambas retornam `1`, mantêm `stderr == ""` e emitem em `stdout` um único JSON válido de 10 chaves com `status == "blocked"`, `exit_code == 1`, `command == "cli"` e `error.code == "INVALID_ARGUMENT"`.

### 13. `test_main_agent_emits_json_stdout_without_blocking_stdin`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que `main_agent(["acao_inexistente"])` (`sdd_agent`) executa ponta a ponta sem bloquear em `stdin`, emitindo um único envelope JSON ACI em `stdout` e mantendo `stderr` vazio.
- **Entrada / Estado inicial:** Chamada `main_agent(["acao_inexistente"])` com `sys.stdin` simulando TTY (`NullStdin`) e `sys.stdout`/`sys.stderr` redirecionados para `io.StringIO`.
- **Doubles / Fixtures / Mocks:** Fixture `monkeypatch` em `sys.stdin`, `sys.stdout` e `sys.stderr`.
- **Resultado esperado:** Retorna `1`, mantém `stderr == ""` e emite um único JSON válido de 10 chaves em `stdout` com `status == "blocked"`, `exit_code == 1`, `command == "acao_inexistente"` e `error.code == "INVALID_ARGUMENT"`.

### 14. `test_main_entrypoints_handle_unexpected_bootstrap_failure`
- **Camada:** Integração / Contrato
- **O que valida:** Garante que falhas inesperadas no bootstrap são capturadas com segurança por `main()` (texto e `--json`) e `main_agent()`, retornando `exit_code == 3` com traceback em `stderr` e formato adequado em cada modo.
- **Entrada / Estado inicial:** `SharedContextFactory.create` substituído para lançar `RuntimeError("falha critica de bootstrap")` ao executar `main(["status"])`, `main(["status", "--json"])` e `main_agent(["status"])`.
- **Doubles / Fixtures / Mocks:** Fixture `monkeypatch` sobre `SharedContextFactory.create`, `sys.stdin`, `sys.stdout` e `sys.stderr`.
- **Resultado esperado:** As três chamadas retornam `3` com traceback em `stderr`; `main(["status"])` mantém `stdout == ""` e imprime o erro formatado em `stderr`; `main(["status", "--json"])` e `main_agent(["status"])` emitem um único JSON válido de 10 chaves em `stdout` (`status == "error"`, `exit_code == 3`, `command == "bootstrap"`, `error.code == "INTERNAL_ERROR"`).

### 15. `test_runner_protocols_and_thin_call_delegation`
- **Camada:** Contrato / Arquitetura
- **O que valida:** Garante que os protocolos de `cli/runner/ports.py` declaram `@abstractmethod`, que `CliRunner` e `CliBootstrapErrorHandler` herdam explicitamente desses protocolos e que seus métodos `__call__` delegam sem lógica de controle de fluxo.
- **Entrada / Estado inicial:** Inspeção via `issubclass` e `__isabstractmethod__` dos protocolos/implementações e análise via `ast` dos métodos `__call__` em `src/py_sdd_toolkit/cli/runner/`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** `CliRunnerProtocol.__call__` e `CliBootstrapErrorHandlerProtocol.__call__` possuem `__isabstractmethod__ is True`; `CliRunner` e `CliBootstrapErrorHandler` herdam explicitamente dos respectivos protocolos; nenhum `__call__` sob `cli/runner/` contém nós `If`, `For`, `While`, `Try` ou `Match`.

### 16. `test_runner_facades_and_layer_boundaries`
- **Camada:** Contrato / Arquitetura
- **O que valida:** Garante reexportação completa por identidade em `app/__init__.py`, `cli/runner/__init__.py` e `cli/__init__.py`, entrypoint mínimo em `main.py` e respeito estrito às fronteiras de importação entre camadas.
- **Entrada / Estado inicial:** Verificação por identidade (`is`) de `__all__` das três fachadas e análise via `ast` de `src/py_sdd_toolkit/app/bootstrap.py`, `src/py_sdd_toolkit/cli/runner/**/*.py` e `src/py_sdd_toolkit/main.py`.
- **Doubles / Fixtures / Mocks:** Nenhum.
- **Resultado esperado:** Todas as fachadas reexportam por identidade todos os novos símbolos públicos; `app/bootstrap.py` não importa `cli` nem `services`; `cli/runner/` não importa `services` e `cli/runner/models.py` não importa `sys`; `main.py` define apenas as funções `main` e `main_agent`, sem classes, sem `try/except` e sem importar `py_sdd_toolkit.app`, `py_sdd_toolkit.services` ou `sys`.
