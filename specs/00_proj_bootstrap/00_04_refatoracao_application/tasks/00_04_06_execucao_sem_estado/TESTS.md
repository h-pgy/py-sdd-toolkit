---
status: locked
---

# Plano de Testes — Task 06: Execução sem estado

- **Arquivos:** `tests/application/base/use_case/test_execution.py` (novo, 4 testes) e `tests/application/base/use_case/test_use_case.py` (5 testes novos).
- **Total:** 9 testes, 11 casos com a parametrização. Três deles já existiam e mudam de arquivo.
- **Fase Red:** os testes 1 a 8 falham. O 9 é de comportamento que já existe e passa de primeira; a **quebra** que prova que ele detecta o erro está descrita nele. Os testes antigos que também falham estão na última tabela.
- **Doubles:** os que já existem em `test_use_case.py`: comandos que gravam eventos (`execute:cmd1:a`, `undo:cmd1`), validador de estado falso e logger falso. O log de rollback é lido com `caplog`.

---

## Execução (`UseCaseExecution`)
Camada: unitário de `application/base/use_case/`. Testada direto, sem caso de uso.

### 1. `test_rollback_undoes_completed_commands_in_lifo_order_idempotently`
- **Valida:** só o que terminou é desfeito, em ordem inversa e uma vez só.
- **Entrada:** `cmd1` e `cmd2` terminam, `cmd3` levanta `BlockedActionError` no meio; depois, `rollback()` duas vezes.
- **Esperado:** `run_command()` devolve a saída de `cmd1` e `cmd2` e deixa subir o erro de `cmd3`. Eventos: as três execuções, `undo:cmd2` e `undo:cmd1`. Nenhum aviso.

### 2. `test_rollback_records_warning_for_irreversible_command_and_continues_unwinding`
- **Valida:** comando irreversível vira aviso e não interrompe o rollback.
- **Entrada:** `cmd1` reversível e `cmd2` irreversível; `rollback()`.
- **Esperado:** `cmd1` desfeito, um aviso `ROLLBACK_IRREVERSIBLE` com a classe do comando em `target` e um registro de log, de nível `WARNING`.

### 3. `test_rollback_records_warning_for_undo_exception_and_continues_unwinding`
- **Valida:** falha no `undo()` vira aviso e não interrompe o rollback.
- **Entrada:** `cmd1` normal e `cmd2` com `RuntimeError` no `undo()`; `rollback()`.
- **Esperado:** `undo` chamado nos dois, um aviso `ROLLBACK_FAILED` com a mensagem do erro e a classe do comando, e um registro de log de nível `ERROR`, com a exceção.

### 4. `test_warnings_keep_order_of_use_case_and_rollback`
- **Valida:** `warnings` junta os avisos do caso de uso e os do rollback, na ordem em que surgiram.
- **Entrada:** `add_warning()`, um comando irreversível e `rollback()`.
- **Esperado:** o aviso criado, inteiro, e depois o `ROLLBACK_IRREVERSIBLE`.

## Caso de uso (`BaseUseCase.run`)
Camada: unitário de `application/base/use_case/`. Os testes 5, 6 e 9 chamam a mesma instância duas vezes.

### 5. `test_failure_after_success_undoes_only_its_own_commands`
- **Valida:** uma falha não desfaz os comandos da execução anterior (defeito 1).
- **Entrada:** a primeira execução roda `cmd1` e termina bem; a segunda roda `cmd2` e levanta `BlockedActionError`.
- **Esperado:** `undo:cmd2` acontece e `undo:cmd1` não.

### 6. `test_warnings_do_not_leak_into_next_run` (2 casos)
- **Valida:** o aviso é só da execução que o gerou.
- **Entrada:** a primeira execução chama `add_warning()` e termina bem; a segunda não avisa nada e termina bem, ou falha com `BlockedActionError`.
- **Esperado:** a primeira resposta traz o aviso; a segunda, nenhum.

### 7. `test_interruption_undoes_completed_commands_and_keeps_rising` (2 casos)
- **Valida:** Ctrl+C e `sys.exit()` desfazem os comandos concluídos e continuam subindo (defeito 4).
- **Entrada:** `cmd1` e `cmd2` terminam; `cmd3` é interrompido no meio por `KeyboardInterrupt` ou por `SystemExit`.
- **Esperado:** a mesma exceção sai de `run()`. Eventos: as três execuções, `undo:cmd2` e `undo:cmd1`.

### 8. `test_warning_added_by_use_case_appears_on_success`
- **Valida:** o caso de uso pode avisar algo sem falhar.
- **Entrada:** `_execute` chama `add_warning()` e devolve os dados.
- **Esperado:** status `ok`, dados presentes e o aviso inteiro em `warnings`.

### 9. `test_context_and_state_do_not_leak_into_next_run` (já passa)
- **Valida:** contexto e estado de uma execução não aparecem na seguinte.
- **Entrada:** a primeira execução termina bem, com contexto preenchido e o estado `SPEC_READY`; a segunda falha em `_resolve_context`.
- **Esperado:** a segunda resposta traz o contexto vazio e o estado inicial.
- **Quebra:** duas, uma por vez: não reiniciar o estado no começo de `run()`; guardar o contexto na instância.

---

## Testes antigos que mudam
Os da seção 4 da `TASK.md`. Todo caso de uso de teste passa a declarar `_execute(self, input_dto, execution)`; quando só isso muda, o teste não está na tabela e continua passando.

| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_command_executor_and_use_case_rollback_reversible_commands_in_lifo_order_idempotently` | Vira o teste 1 | Falha |
| Os dois `test_rollback_records_warning_for_...` | Viram os testes 2 e 3, com o mesmo nome | Falham |
| `test_use_case_translates_application_errors_preserving_status_metadata_and_warnings` | Só a chamada: `execution.run_command()` | Falha |
| `test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging` | Idem | Falha |
| `test_unregistered_next_action_on_success_keeps_result_and_commands` | Idem | Falha |
| `test_next_action_warning_does_not_leak_into_next_run` | Idem | Falha |
| `test_unregistered_next_action_on_error_keeps_original_error` | Idem | Falha |
| `test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state` | Idem | Falha |
| `test_use_case_public_facades_export_all_contracts_and_preserve_app_exports` | Entra `UseCaseExecution`; saem `CommandExecutor` e `ReversibleCommand` | Falha |
| `test_base_facade_exports_container_preserving_existing_base_and_app_exports` | Entra `UseCaseExecution`, sai `CommandExecutor` | Falha |
| `test_commands_public_facades_export_all_contracts_and_preserve_app_exports` | Sai `ReversibleCommand` | Falha |
| `test_base_facade_exports_orchestrator_preserving_app_exports` | Sai `ReversibleCommand` | Passa |
| `test_base_command_and_reversible_command_enforce_abstract_execute_and_undo` | Só `BaseCommand`; vira `test_base_command_enforces_abstract_execute_and_undo` | Passa |
| `test_reversible_command_executes_typed_io_and_reverts_state_on_undo` | Usa `BaseCommand`; vira `test_command_executes_typed_io_and_reverts_state_on_undo` | Passa |
| `test_irreversible_command_requires_only_execute_and_raises_on_undo` | Perde a asserção que cita `ReversibleCommand` | Passa |

Os quatro que passam só perdem referências a `ReversibleCommand`: o comportamento que verificam já existe.

## O que já está coberto e não se repete
- **Falha leva os avisos da execução na resposta:** `test_use_case_translates_application_errors_...`; a ordem deles está no teste 4.
- **Bloqueio na fase 2 leva o contexto e o estado da fase 1:** `test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot`.
- **Falha na fase 1 ou em `_resolve_context` leva o estado inicial:** `test_phase1_corrupted_error_...` e `test_resolve_context_...`.
- **Respostas da CLI:** os testes da task 02, em que só a assinatura de `_execute` na fixture muda.
- **Nomes que saem do código:** o `grep` dos critérios da `TASK.md`.
