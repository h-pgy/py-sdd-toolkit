---
status: approved
task_type: task
spec_version: 1
depends_on:
  - 00_04_03_mover_para_application
allowed_existing_files:
  - src/py_sdd_toolkit/application/error_handling/exceptions.py
  - src/py_sdd_toolkit/cli/__init__.py
  - src/py_sdd_toolkit/cli/formatters/__init__.py
  - src/py_sdd_toolkit/cli/router/__init__.py
  - src/py_sdd_toolkit/cli/router/ports.py
  - src/py_sdd_toolkit/cli/router/dispatchers/agent.py
  - src/py_sdd_toolkit/cli/router/dispatchers/human.py
  - src/py_sdd_toolkit/cli/router/emitters/__init__.py
  - src/py_sdd_toolkit/cli/router/emitters/emitter.py
  - src/py_sdd_toolkit/cli/router/emitters/error_mapper.py
  - src/py_sdd_toolkit/cli/runner/error_handler.py
  - tests/conftest.py
  - tests/test_main.py
  - tests/cli/router/emitters/test_emitters.py
  - tests/cli/router/test_router.py
---

# Task 04: Resposta de erro única

## 1. Objetivo
Ter na `cli/` um só lugar que transforma exceção em resposta, para qualquer exceção, e responder com o comando certo (defeito 5 da `IDEACAO.md`). A unidade é a borda `cli/`.

Vem antes dos contratos de `application/` porque, na task 07, o erro passa a subir do caso de uso. Quando isso acontecer, a `cli/` já precisa saber lê-lo inteiro.

## 2. Código relacionado
- `src/py_sdd_toolkit/cli/router/emitters/error_mapper.py`: a conversão de hoje, que ignora contexto, estado e avisos.
- `src/py_sdd_toolkit/cli/runner/error_handler.py`: responde sempre `bootstrap` e `INTERNAL_ERROR`.
- `src/py_sdd_toolkit/cli/router/dispatchers/human.py` e `agent.py`: `_dispatch()` só captura `ApplicationError`.

## 3. Arquivos
```text
src/py_sdd_toolkit/
├── application/error_handling/
│   └── exceptions.py        # [A] ApplicationError ganha context, state e warnings
└── cli/
    ├── __init__.py          # [A] sai map_application_error
    ├── formatters/
    │   ├── __init__.py      # [A] exporta build_error_result
    │   └── error.py         # [C] build_error_result()
    ├── router/
    │   ├── __init__.py      # [A] sai map_application_error
    │   ├── ports.py         # [A] emit_error aceita Exception
    │   ├── dispatchers/
    │   │   ├── agent.py     # [A] captura qualquer exceção, já com o comando
    │   │   └── human.py     # [A] idem
    │   └── emitters/
    │       ├── __init__.py      # [A] sai map_application_error
    │       ├── emitter.py       # [A] usa build_error_result e escreve o traceback
    │       └── error_mapper.py  # [D] trocado por formatters/error.py
    └── runner/
        └── error_handler.py     # [A] usa build_error_result; mantém código e status
tests/
├── conftest.py              # [A] run_cli simula erro na montagem do contexto e do caso de uso
├── test_main.py             # [A] testes novos do campo command
└── cli/
    ├── formatters/test_error.py          # [C] build_error_result
    └── router/
        ├── test_router.py                # [A] ver a seção 4
        └── emitters/test_emitters.py     # [A] ver a seção 4
```

## 4. Testes que mudam
- `test_map_application_error_preserves_status_metadata_and_next_action`: sai. O conteúdo vai para `test_error.py`.
- `test_cli_router_protocols_inheritance_thin_call_and_facade_boundaries`: sai. Congela a estrutura antiga, exige que todo `__call__` só repasse e cita `map_application_error`.

## 5. Snippets

**Campos novos do `ApplicationError`** (`application/error_handling/exceptions.py`). Não entram no construtor: quem levanta o erro não os conhece. O caso de uso os preenche na task 07; até lá ficam vazios.

```python
class ApplicationError(Exception):
    context: WorkflowContext | None = None
    state: StateSnapshot | None = None
    warnings: tuple[WarningItem, ...] = ()
```

**Conversão** (`cli/formatters/error.py`). Exceção que não é `ApplicationError` vira `INTERNAL_ERROR`, sem levar contexto nem avisos. Campo vazio vira o valor padrão do envelope.

```python
def build_error_result(command: str, exc: Exception) -> ExecutionResult[Never]:
    if not isinstance(exc, ApplicationError):
        return ExecutionResult[Never](
            status=ResultStatus.ERROR,
            action=command,
            error=ExecutionError(code=ErrorCode.INTERNAL_ERROR, message=str(exc)),
        )
    return ExecutionResult[Never](
        status=exc.status,
        action=command,
        error=ExecutionError(
            code=exc.code,
            message=exc.message,
            violations=exc.violations,
            log_path=exc.log_path,
        ),
        warnings=exc.warnings,
        next_action=exc.next_action,
        context=exc.context or WorkflowContext(),
        state=exc.state or NeutralState().to_snapshot(),
    )
```

**Emissor** (`cli/router/emitters/emitter.py`). O traceback só sai em exceção inesperada, porque `ApplicationError` já traz código e mensagem. `CliBootstrapErrorHandler` faz o mesmo, com o comando `bootstrap`.

```python
def emit_error(self, action: str, exc: Exception, *, io: CliIO) -> int:
    if not isinstance(exc, ApplicationError):
        traceback.print_exception(exc, file=io.stderr)
    result = build_error_result(action, exc)
    self._error_writer(self._error_formatter(result), io=io)
    return resolve_exit_code(result.status)
```

Nos dispatchers, `except ApplicationError` vira `except Exception`. O nome usado quando ainda não há comando continua `cli` ou `agent`. O que ainda chega ao `CliRunner` é a falha na montagem do contexto.

Para detalhar: `_dispatch()` dos dois modos e `CliBootstrapErrorHandler._handle()`.

## 6. Critérios de conclusão
- [ ] `build_error_result` preserva código, status, mensagem, violações, `log_path` e próxima ação nos três tipos de `ApplicationError`.
- [ ] Ele usa `context`, `state` e `warnings` do erro e, se vazios, o valor padrão.
- [ ] Exceção comum vira `INTERNAL_ERROR` com status `error`.
- [ ] Exceção inesperada fora do caso de uso, com comando conhecido, responde com esse comando em `sdd` e em `sdd_agent`, com traceback em `stderr`.
- [ ] `ApplicationError` na montagem do contexto responde `bootstrap`, com o próprio código e status e sem traceback.
- [ ] Sem comando válido, `command` continua `cli` no `sdd` e `agent` no `sdd_agent`.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
