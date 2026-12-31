---
status: locked
---

# Plano de Testes — Task 09: Leitura da entrada

- **Arquivos:** `tests/test_main.py` (5 testes novos) e `tests/cli/parser/test_stdin.py` (1 novo e 1 que vem de `test_streams.py`) e `tests/cli/utils/test_utils.py` (1 novo). `tests/cli/parser/test_argv.py` recebe os três de `test_parsers.py`. O resto é teste antigo que acompanha o contrato.
- **Total:** 7 testes novos, 10 casos com a parametrização.
- **Fase Red:** falham os testes 1 a 3 e 6, os movidos e os antigos marcados com "Falha" nas tabelas. O 4, o 5 e o 7 passam de primeira, porque o comportamento já existe; a **quebra** que prova que eles detectam o erro está descrita em cada um.
- **Doubles:** `stdin` falso no unitário: um que falha se for lido, um que devolve um texto e um que levanta erro na leitura. De ponta a ponta, a fixture `run_cli`, cujo parâmetro `stdin` passa a aceitar também `None` (fechado) e um stream pronto (bytes inválidos).
- **Código em `src/` nesta etapa:**
  - `parser/models.py`: as duas invocações e os dois bindings, completos, porque são só dados.
  - `parser/defaults.py`, `parser/argv.py` e `parser/stdin.py`: só as assinaturas, em `NotImplementedError`.
  - `router/dispatchers/{agent,human}.py`: saem os parâmetros `argv_parser` e `stdin_resolver`. Até a implementação, cada dispatcher cria por dentro as leituras de hoje. `router/factory.py` deixa de passar os dois.
  - As fachadas, `CliIO`, `ports.py`, os arquivos que saem e o `architecture.md` ficam para a implementação.

---

## CLI de ponta a ponta
Camada: contrato da borda, pela `main` e pela `main_agent`, com a ação `demo`.

### 1. `test_agent_with_closed_stdin_runs_with_empty_input`
- **Valida:** `stdin` fechado e sem `--input` vale como sem entrada.
- **Entrada:** `sdd_agent demo`, com `sys.stdin` igual a `None`, como o Python o deixa nesse caso.
- **Esperado:** saída `0`, `stderr` vazio e o envelope completo de sucesso, com `name` no valor padrão.

### 2. `test_agent_blocks_invalid_bytes_in_stdin` (2 casos: `strict` e `surrogateescape`)
- **Valida:** byte inválido é bloqueado, nos dois jeitos de o Python abrir `stdin`.
- **Entrada:** `sdd_agent demo`, com os bytes `{"name": "\xff"}` no pipe. Fora o byte, o JSON é válido: hoje, com `surrogateescape`, a ação roda com o dado corrompido.
- **Esperado:** saída `1`, `stderr` vazio, `status` `blocked`, `command` `demo` e código `INVALID_ARGUMENT`.

### 3. `test_human_blocks_arguments_of_action_without_binding` (2 casos: texto e `--json`)
- **Valida:** argumento que ninguém sabe ler bloqueia a ação, em vez de ser descartado.
- **Entrada:** `sdd demo --x y` e `sdd demo --x --json y`.
- **Esperado:** saída `1`, com `[BLOCKED] demo`, `INVALID_ARGUMENT` e os argumentos `--x y` na mensagem. Em texto, sai em `stderr`, com `stdout` vazio; em `--json`, o contrário.

### 4. `test_agent_schema_answers_with_closed_stdin`
- **Valida:** `schema` não depende de `stdin`.
- **Entrada:** `sdd_agent schema demo`, com `stdin` fechado.
- **Esperado:** saída `0`, `stderr` vazio e `data.action` igual a `demo`.
- **Quebra:** ler `io.stdin` antes de separar `schema` de ação, em `AgentModeDispatcher`.

### 5. `test_unknown_action_with_arguments_is_reported_as_unregistered`
- **Valida:** ação inexistente com argumentos responde que a ação não existe, e não que os argumentos são inválidos.
- **Entrada:** `sdd nao_existe --x y`.
- **Esperado:** saída `1`, `stdout` vazio e, em `stderr`, "Ação não registrada: 'nao_existe'".
- **Quebra:** recusar os argumentos em `CliActionExecutor` antes de consultar o registro.

## Leitura de `stdin` (`AgentPayloadReader`)
Camada: unitário de `cli/parser/`.

### 6. `test_read_failure_is_blocked`
- **Valida:** falha do sistema na leitura vira erro de entrada, e não erro interno.
- **Entrada:** `stdin` falso, que não é terminal e levanta `OSError` em `read()`.
- **Esperado:** `BlockedActionError` com código `INVALID_ARGUMENT`.

## Flags da próxima ação (`params_to_cli_flags`)
Camada: unitário de `cli/utils/`. Pedido na aprovação deste plano; não depende do resto da task.

### 7. `test_params_to_cli_flags_neutralizes_shell_metacharacters` (2 casos: valor simples e valor em lista)
- **Valida:** valor com comando de shell sai entre aspas no comando sugerido pelo `sdd`, e o shell o trata como texto. O modo agente já tem o teste equivalente, `test_next_action_formatter_agent_command_neutralizes_shell_metacharacters`.
- **Entrada:** `x; echo $(id)`, direto e dentro de uma lista.
- **Esperado:** `--name 'x; echo $(id)'`, exatamente.
- **Quebra:** tirar o `shlex.quote` de cada um dos dois ramos.

---

## Testes antigos que mudam
Os da seção 4 da `TASK.md`.

### Mudam de lugar
Todos falham na fase Red.

| Teste | Vai para | O que muda |
|---|---|---|
| `test_human_argv_parser_extracts_json_flag_action_and_args_in_any_position` | `parser/test_argv.py` | Chama `parse_human_argv()`. Mesmos casos |
| `test_agent_argv_parser_parses_schema_and_action_invocations` | `parser/test_argv.py` | Chama `parse()` e espera `AgentInvocation`. Mesmos casos |
| `test_agent_argv_parser_rejects_invalid_invocations_and_flags` | `parser/test_argv.py` | Chama `parse()` e vira parametrizado. Os 10 casos ficam e passam a conferir também a mensagem de hoje. Entram 2: `schema --x` e `--flag --schema` |
| `test_stdin_resolvers_passthrough_and_agent_precedence` | `parser/test_stdin.py` | Vira `test_payload_follows_precedence`, parametrizado e sem o passthrough. Entra o `stdin` fechado, com e sem `--input`. O caso do terminal usa um `stdin` que falha se for lido, porque ler ali travaria o comando |

`tests/cli/router/parsers/test_parsers.py` sai. `test_streams.py` perde esse teste, os doubles e os imports dele.

### Ficam no lugar
| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_cli_human_command_binding_defaults_custom_callables_and_immutability` | O padrão devolve `{}` só sem argumentos | Falha |
| `test_cli_agent_command_binding_defaults_custom_callables_and_immutability` | Só o import | Falha |
| `test_cli_parser_public_facade_exports_all_contracts` | A fachada de `parser/` é exatamente: os dois bindings, o protocolo deles, as duas invocações e as três leituras. A de `cli/` continua com os bindings e o protocolo | Falha |
| Em `test_dispatchers.py`, `test_human_mode_dispatcher_supports_json_mode_and_error_streams` | Import dos bindings e montagem sem os dois parâmetros | Falha |
| Os outros de `test_dispatchers.py` | O mesmo | Passa |
| Em `test_router.py`, `test_cli_router_dispatches_by_registry_...` | Só o import dos bindings | Passa |
| Os outros de `test_router.py` | Só o import dos bindings | Falha |

Os de `test_dispatchers.py` e `test_router.py` que falham usam a leitura padrão dos bindings, que nesta etapa é stub. As asserções dos dois arquivos não mudam.

## O que já está coberto e não se repete
- **`sdd demo` sem argumentos roda:** `test_text_success_is_written_to_stdout`.
- **`--input` vence o pipe, e pipe vazio vale `{}`, de ponta a ponta:** `test_agent_input_follows_precedence`.
- **Erro em `argv` do `sdd_agent` sai com `command` igual a `agent`:** `test_agent_without_valid_command_answers_as_agent` e o caso `strict --flag-ruim` de `test_dispatchers.py`.
- **`models.py` sem função, `human.py` e `agent.py` fora de `cli/parser/`, e `architecture.md`:** os critérios da `TASK.md`, conferidos por comando na implementação.
