---
status: locked
---

# Plano de Testes — Task 10: Roteiro único da CLI

- **Arquivos:** `tests/test_main.py` (2 testes novos) e `tests/cli/runner/test_runner.py` (reescrito: 9 novos e 2 que vêm do arquivo atual). O resto é teste antigo que acompanha o contrato.
- **Total:** 11 testes novos e 2 reescritos, 27 casos com a parametrização. Fica abaixo do alerta de 15.
- **Fase Red:** falham o teste 1, no caso `acao`, todos os de `test_runner.py` e a fachada de `parser/`. O caso `schema` do teste 1 e o teste 2 passam de primeira, porque o comportamento já existe; a **quebra** que prova que eles detectam o erro está descrita em cada um.
- **Doubles:**
  - Um `stdin` que falha se alguém o consultar. Em `test_runner.py` ele é o padrão, então todo teste de lá também prova que o `sdd` nunca lê `stdin` e que `--input` dispensa a leitura.
  - Em `test_runner.py`, uma ação `echo`, que devolve a entrada recebida, sugere uma próxima ação e, se pedido, levanta um erro. A ação `demo` do `conftest.py` não serve: não sugere próxima ação e só entra pela `main`, que não aceita bindings. O `conftest.py` não muda.
- **Código em `src/` nesta etapa:**
  - `cli/models.py` (`CliIO`), `runner/models.py` (`CliRequest`) e `formatters/protocols.py`: completos, porque são só dados e contrato. A fachada de `formatters/` passa a importar o protocolo de lá.
  - `runner/runner.py`: `CliRunner` com o construtor novo e `run()` em `NotImplementedError`. O corpo de hoje fica em uma classe provisória, `_OldCliRunner`, que só a `CliRunnerFactory` usa. Assim a `main` continua no roteiro antigo e os testes de ponta a ponta seguem verdes. A implementação apaga os dois.
  - `runner/factory.py`: `build_cli_runner()` em `NotImplementedError`, com os dois bindings padrão.
  - `router/`, o que mais sai, `main.py`, `parser/`, as fachadas de `cli/`, `parser/` e `runner/` e o `architecture.md` ficam para a implementação.

---

## CLI de ponta a ponta
Camada: contrato da borda, pela `main_agent`, com a ação `demo`.

### 1. `test_agent_reports_unknown_action_without_reading_stdin` (2 casos: `acao` e `schema`)
- **Valida:** ação inexistente é recusada antes de alguém ler `stdin`.
- **Entrada:** `sdd_agent nao_existe` e `sdd_agent schema nao_existe`, com o `stdin` que falha se consultado.
- **Esperado:** saída `1`, `stderr` vazio, `status` `blocked`, `command` `nao_existe`, código `INVALID_ARGUMENT` e a mensagem "Ação não registrada: 'nao_existe'.".
- **Quebra (`schema`):** ler `stdin` antes de separar `schema` de ação, em `AgentModeDispatcher`.

### 2. `test_agent_schema_request_answers_without_reading_stdin_or_building_use_case`
- **Valida:** um pedido de schema, que só pergunta quais campos a ação aceita, é respondido pelo registro, sem ler `stdin` nem montar o caso de uso, porque nada será executado.
- **Entrada:** `sdd_agent schema demo`, com o `stdin` que falha se consultado e uma montagem do caso de uso que levanta erro.
- **Esperado:** saída `0`, `stderr` vazio e `data.action` igual a `demo`.
- **Quebra:** a mesma do teste 1 e, depois, montar o caso de uso antes de responder o schema.

## Roteiro (`CliRunner`)
Camada: contrato da borda, pelo `run()`, com contexto, streams e bindings passados no construtor. Ação `echo`.

### 3. `test_custom_parse_args_feeds_the_action` (2 casos: `sdd` e `sdd_agent`)
- **Valida:** o `parse_args` do binding é quem monta a entrada da ação.
- **Entrada:** `echo ana --json`, com binding que lê o primeiro argumento como `name`; `echo --input '{"alias": "ana"}'`, com binding que troca `alias` por `name`.
- **Esperado:** saída `0` e `data` igual a `{"name": "ana"}`.

### 4. `test_custom_render_writes_the_success` (2 casos: `sdd` e `sdd_agent`)
- **Valida:** o `render` do binding escreve o sucesso.
- **Entrada:** `echo`, com um `render` que devolve `PROPRIO:echo`.
- **Esperado:** saída `0`, `stdout` exatamente `PROPRIO:echo` e uma quebra de linha, e `stderr` vazio.

### 5. `test_custom_render_does_not_change_other_responses` (4 casos: `--json`, erro no `sdd`, erro no `sdd_agent` e `schema`)
- **Valida:** fora do sucesso normal, o `render` do binding não é usado.
- **Entrada:** a mesma chamada, com e sem o `render` próprio.
- **Esperado:** saída, `stdout` e `stderr` iguais nas duas, e sem `PROPRIO`.

### 6. `test_next_action_is_written_in_the_format_of_the_mode` (4 casos: sucesso e erro, em `sdd --json` e `sdd_agent`)
- **Valida:** o comando sugerido é do mesmo entrypoint que foi chamado, também quando quem sugere é o erro.
- **Entrada:** `echo`, com a próxima ação `gate` e o parâmetro `task_id` igual a `12`.
- **Esperado:** `next_action.command` igual a `sdd gate --task-id 12` no `sdd` e a `sdd_agent gate --input '{"task_id": "12"}'` no `sdd_agent`.

### 7. `test_context_without_action_registry_answers_as_bootstrap` (2 casos: `sdd --json` e `sdd_agent`)
- **Valida:** contexto incompleto conta como falha de montagem. Reescreve `test_cli_runner_factory_fails_when_custom_context_omits_action_registry`.
- **Entrada:** `echo`, com um `SharedContext` sem `ActionRegistry`.
- **Esperado:** saída `3`, `stderr` vazio, porque o erro é um `ApplicationError`, `command` `bootstrap`, código `INTERNAL_ERROR` e a mensagem citando `ActionRegistry`.

### 8. `test_success_that_stdout_cannot_encode_answers_internal_error` (2 casos: `sdd --json` e `sdd_agent`)
- **Valida:** falha na escrita do sucesso ainda vira resposta.
- **Entrada:** `echo`, com `✓` em `name` e `stdout` em `latin-1`.
- **Esperado:** saída `3`, e `stdout` com um envelope só: `command` `echo` e código `INTERNAL_ERROR`.

### 9. `test_text_exception_in_binding_names_the_command` (2 casos: `parse_args` e `render`)
- **Valida:** erro no código de um binding do `sdd` responde com o comando chamado.
- **Entrada:** `echo`, com o `parse_args` ou o `render` levantando `RuntimeError`.
- **Esperado:** saída `3`, `stdout` vazio e, em `stderr`, um traceback seguido de `[ERROR] echo` e de `INTERNAL_ERROR`.

### 10. `test_json_exception_in_binding_names_the_command` (2 casos: `parse_args` e `render`)
- **Valida:** o mesmo, no `sdd_agent`.
- **Esperado:** saída `3`, um traceback em `stderr` e, em `stdout`, um envelope só, com `command` `echo` e código `INTERNAL_ERROR`.

### 11. `test_keyboard_interrupt_leaves_without_response`
- **Valida:** Ctrl+C não vira resposta.
- **Entrada:** `echo`, com o `parse_args` levantando `KeyboardInterrupt`.
- **Esperado:** `KeyboardInterrupt` sobe, e `stdout` e `stderr` ficam vazios.

## Montagem (`build_cli_runner`)
Camada: contrato da borda.

### 12. `test_build_cli_runner_uses_the_given_bindings` (2 casos: `sdd` e `sdd_agent`)
- **Valida:** o binding informado chega ao runner do modo certo. É por aqui que uma ação nova registra o seu.
- **Entrada:** `build_cli_runner(modo, ..._bindings=...)`, com `build_shared_context` e os streams de `sys` trocados, e um `render` próprio.
- **Esperado:** saída `0` e `stdout` com o texto do `render`.

### 13. `test_runner_public_facade_exports_only_the_runner_and_its_builder`
- **Valida:** a fachada de `runner/` é exatamente `CliRunner` e `build_cli_runner`. Reescreve `test_runner_facades_and_layer_boundaries`.

---

## Testes antigos que mudam
Os da seção 4 da `TASK.md`.

### Saem
| Teste | O que cobre o comportamento depois |
|---|---|
| `router/test_router.py`, inteiro | Execução e erros: `test_main.py`. Bindings e próxima ação: 3 a 6. Entrada que não passa na validação: `test_action_registry.py`. O despacho por dicionário e o validador injetado deixam de existir |
| `router/dispatchers/test_dispatchers.py`, inteiro | Bindings: 3 a 5. Próxima ação: 6. `schema`: 1, 2 e `test_main.py`. Precedência da entrada e erros: `test_main.py`, `test_stdin.py` e `test_argv.py` |
| `router/emitters/test_emitters.py`, inteiro | Destino de sucesso e erro: `test_main.py`, 4 e 5. O emissor deixa de existir |
| `router/streams/test_streams.py`, inteiro | Nada: `CliIO` não tem mais valor padrão, e os writers e nulos saem |
| Em `test_runner.py`: os de `CliModeSpec`, `io_factories`, `CliBootstrapErrorHandler`, modos avulsos, repasse ao router e ao tratador, e `test_runner_protocols_and_thin_call_delegation` | Falha na montagem e `sys.argv`: `test_main.py`. O resto verificava peças que saem |

### Ficam, com ajuste
| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_cli_parser_public_facade_exports_all_contracts` | Saem `CliCommandBindingProtocol` e as linhas sobre `cli` | Falha: a fachada ainda exporta o protocolo |
| Os dois de binding em `test_parser.py` | Sai a anotação com o protocolo | Passa |
| `test_cli_formatters_public_facade_exports_all_contracts` | Saem as linhas sobre `cli`; o protocolo vem de `formatters/protocols.py` | Passa |
| `test_cli_utils_public_facade_exports_all_contracts` | Saem as linhas sobre `cli` | Passa |
| `test_cli_models_facade_exports_and_cli_layer_boundaries` | Sai a verificação da fachada; fica a dos imports entre camadas, com o nome `test_cli_layer_boundaries` | Passa |
| Os de `test_stdin.py` | Os `stdin` falsos herdam de `io.StringIO` | Passa |
| Dois de `test_main.py` | `NullStdin` vira `io.StringIO`. Nenhuma asserção muda | Passa |

## O que já está coberto e não se repete
- **`command` igual a `bootstrap`, `cli`, `agent` e ao comando chamado, nos dois modos:** `test_main.py`, menos os casos 7 a 10.
- **Sucesso em `stdout` e erro em `stderr`, no texto, e tudo em `stdout`, no JSON:** `test_main.py`.
- **`stdin` fechado roda a ação com `{}`, e `schema` responde:** `test_main.py`, da task 09.
- **O que sai do código, `except`, `Protocol`, marcadores, `cli/__init__.py` vazio e `architecture.md`:** os critérios da `TASK.md`, conferidos por comando na implementação.
