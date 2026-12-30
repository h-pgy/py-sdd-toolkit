---
status: approved
task_type: task
spec_version: 1
depends_on:
  - 00_04_05_proxima_acao_tolerante
allowed_existing_files:
  - src/py_sdd_toolkit/application/__init__.py
  - src/py_sdd_toolkit/application/base/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/base.py
  - src/py_sdd_toolkit/application/base/use_case/command_executor.py
  - src/py_sdd_toolkit/application/base/use_case/lifo_stack.py
  - src/py_sdd_toolkit/application/commands/__init__.py
  - src/py_sdd_toolkit/application/commands/base.py
  - tests/conftest.py
  - tests/application/test_context.py
  - tests/application/base/test_container.py
  - tests/application/base/test_orchestrator.py
  - tests/application/base/use_case/test_use_case.py
  - tests/application/commands/test_commands.py
  - tests/application/registry/actions/test_action_registry.py
  - tests/cli/router/test_router.py
  - tests/cli/router/dispatchers/test_dispatchers.py
---

# Task 06: Execução sem estado

## 1. Objetivo
Tirar do `BaseUseCase` tudo o que é de uma execução só e pôr em `UseCaseExecution`, que nasce e morre em cada `run()`. Com isso:
- uma falha não desfaz mais os comandos de uma execução anterior (defeito 1);
- Ctrl+C desfaz os comandos concluídos e continua subindo (defeito 4);
- o caso de uso pode avisar algo no sucesso, com `add_warning()`.

A unidade é do tipo 6: a execução de um caso de uso, em `base/use_case/`. O erro ainda vira resultado dentro do caso de uso. Isso muda na task 07.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/use_case/base.py`: `_warnings`, `_state_snapshot` e `run()`.
- `src/py_sdd_toolkit/application/base/use_case/command_executor.py`: execução e rollback de hoje, com a pilha na instância.
- `src/py_sdd_toolkit/application/base/use_case/state_validator.py`: não muda; já entrega o estado da fase 1 por `on_state_evaluated`.

## 3. Arquivos
```text
src/py_sdd_toolkit/application/
├── __init__.py                   # [A] sai ReversibleCommand
├── base/
│   ├── __init__.py               # [A] entra UseCaseExecution, sai CommandExecutor
│   └── use_case/
│       ├── __init__.py           # [A] idem
│       ├── base.py               # [A] cria a execução em run() e a passa a _execute()
│       ├── execution.py          # [C] UseCaseExecution
│       ├── command_executor.py   # [D] absorvido por execution.py
│       └── lifo_stack.py         # [D] uma list basta
└── commands/
    ├── __init__.py               # [A] sai ReversibleCommand
    └── base.py                   # [A] sai ReversibleCommand, que não acrescenta nada a BaseCommand
tests/
├── conftest.py                   # [A] _execute recebe execution
├── application/
│   ├── test_context.py           # [A] idem
│   ├── base/
│   │   ├── test_container.py     # [A] idem, e lista da fachada
│   │   ├── test_orchestrator.py  # [A] idem
│   │   └── use_case/
│   │       ├── test_execution.py # [C] testes do UseCaseExecution
│   │       └── test_use_case.py  # [A] ver a seção 4
│   ├── commands/test_commands.py                 # [A] ver a seção 4
│   └── registry/actions/test_action_registry.py  # [A] _execute recebe execution
└── cli/router/
    ├── test_router.py                    # [A] idem
    └── dispatchers/test_dispatchers.py   # [A] idem
```

## 4. Testes que mudam
- Todo caso de uso de teste passa a declarar `_execute(self, input_dto, execution)` e a chamar `execution.run_command(...)`. Nesses, as asserções não mudam.
- `test_command_executor_and_use_case_rollback_reversible_commands_in_lifo_order_idempotently`, `test_rollback_records_warning_for_irreversible_command_and_continues_unwinding` e `test_rollback_records_warning_for_undo_exception_and_continues_unwinding`: vão para `test_execution.py` e passam a testar `UseCaseExecution` direto. Verificam os mesmos eventos, em `execution.warnings` em vez de `result.warnings`, com `caplog` no lugar do logger falso e sem as asserções de `result.status` e `result.error`.
- `test_use_case_public_facades_export_all_contracts_and_preserve_app_exports`, `test_base_facade_exports_container_preserving_existing_base_and_app_exports`, `test_base_facade_exports_orchestrator_preserving_app_exports` e `test_commands_public_facades_export_all_contracts_and_preserve_app_exports`: listas de nomes atualizadas.
- `test_base_command_and_reversible_command_enforce_abstract_execute_and_undo` e `test_reversible_command_executes_typed_io_and_reverts_state_on_undo`: passam a usar `BaseCommand`.
- `test_irreversible_command_requires_only_execute_and_raises_on_undo`: perde só a asserção que cita `ReversibleCommand`.

## 5. Snippets

**Execução.** O comando só entra na lista depois que termina, porque o que falha no meio limpa o próprio rastro. No rollback, a falha de um comando vira aviso e os outros continuam sendo desfeitos.

```python
class UseCaseExecution:
    def __init__(self, *, state: StateSnapshot) -> None:
        # Vazio até _resolve_context() responder; é o que o erro leva se ela falhar.
        self.context = WorkflowContext()
        self.state = state
        self._warnings: list[WarningItem] = []
        self._executed: list[BaseCommand[Any, Any]] = []

    def run_command(self, command: BaseCommand[TCmdIn, TCmdOut], cmd_input: TCmdIn) -> TCmdOut:
        output = command.execute(cmd_input)
        self._executed.append(command)
        return output

    def rollback(self) -> None:
        while self._executed:
            self._undo(self._executed.pop())

    def _undo(self, command: BaseCommand[Any, Any]) -> None:
        name = type(command).__name__
        try:
            command.undo()
        except IrreversibleCommandError as exc:
            logger.warning("Comando irreversível não foi desfeito: %s", name)
            self.add_warning(
                WarningItem(code="ROLLBACK_IRREVERSIBLE", message=exc.message, target=name)
            )
        except Exception as exc:
            logger.exception("Falha ao desfazer %s", name)
            self.add_warning(WarningItem(code="ROLLBACK_FAILED", message=str(exc), target=name))
```

**`run()`.** Ctrl+C (`KeyboardInterrupt`) e `sys.exit()` (`SystemExit`) não herdam de `Exception`, por isso o segundo `except`: ele desfaz e deixa subir. Um segundo Ctrl+C durante o rollback o interrompe, e o que falta fica por desfazer.

```python
@final
def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
    execution = UseCaseExecution(state=self._initial_state.to_snapshot())
    try:
        return self._run_steps(input_dto, execution)
    except Exception as exc:
        execution.rollback()
        return self._handle_error(exc, execution)
    except (KeyboardInterrupt, SystemExit):
        execution.rollback()
        raise
```

**Passos.** O contexto e o estado vão para `execution` assim que são conhecidos, para o erro levar o que já se sabia. `record_state` só guarda o estado da fase 1.

```python
def _run_steps(
    self, input_dto: TInput, execution: UseCaseExecution
) -> ExecutionResult[TOutput]:
    execution.context = self._resolve_context(input_dto)
    execution.state = self._validate_state(
        execution.context, action=self.action, on_state_evaluated=execution.record_state
    )
    output = self._execute(input_dto, execution)
    next_action, warnings = self._check_next_action(self._build_next_action(output))
    return self._build_success(output, next_action, (*execution.warnings, *warnings), execution)
```

Para detalhar: `_handle_error()`, que chama o `UseCaseErrorHandler` atual com os dados de `execution`, e `_build_success()`.

## 6. Critérios de conclusão
- [ ] A mesma instância, chamada duas vezes, não leva comando, aviso, contexto nem estado de uma execução para a outra. Vale também para sucesso seguido de falha.
- [ ] Os comandos concluídos são desfeitos em ordem inversa. O que falhou no meio não é desfeito.
- [ ] Comando irreversível e falha no `undo()` geram aviso e log, e os outros comandos continuam sendo desfeitos.
- [ ] Ctrl+C durante `_execute` desfaz os comandos concluídos, e `KeyboardInterrupt` continua subindo.
- [ ] Aviso criado com `add_warning()` aparece em `warnings` no sucesso.
- [ ] `grep -rnwE "CommandExecutor|LifoStack|ReversibleCommand|_run_command" src` sai vazio.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
