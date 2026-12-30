---
status: locked
---

# Plano de Testes — Task 07: O erro sobe do caso de uso

- **Arquivos:** `tests/application/base/use_case/test_use_case.py` (3 testes novos) e `tests/test_main.py` (1 teste novo). O resto é teste antigo que acompanha o contrato.
- **Total:** 4 testes novos, 5 casos com a parametrização.
- **Fase Red:** os 4 novos falham, mais os antigos marcados com "Falha" nas tabelas.
- **Doubles:** os que já existem: comandos que gravam eventos (`execute:cmd1:a`, `undo:cmd1`), validador de estado falso e a fixture `run_cli`. O logger falso sai; o log é lido com `caplog`.
- **Código em `src/` nesta etapa:** nada novo para criar, então não há stub. Muda só a anotação de tipo `ResultProtocol` para `ExecutionResult` em `cli/formatters/{human,json,models}.py`, `cli/router/{executor,ports}.py` e `cli/router/emitters/emitter.py`, para os testes passarem no `mypy`. Os corpos e os arquivos que saem ficam para a implementação.

---

## Caso de uso (`BaseUseCase.run`)
Camada: unitário de `application/base/use_case/`.

### 1. `test_application_error_rises_after_undoing_commands_in_lifo_order`
- **Valida:** a falha desfaz os comandos em ordem inversa e sobe o próprio erro, não uma cópia.
- **Entrada:** `cmd1` e `cmd2` terminam; depois, `_execute` levanta um `BlockedActionError` criado fora dele.
- **Esperado:** `run()` levanta o mesmo objeto. Eventos: as duas execuções, `undo:cmd2` e `undo:cmd1`.

### 2. `test_application_error_carries_warnings_of_use_case_rollback_and_next_action`
- **Valida:** o erro leva os avisos das três origens, na ordem em que surgem.
- **Entrada:** `add_warning()`, um comando irreversível e um `BlockedActionError` que sugere uma ação não registrada.
- **Esperado:** em `warnings`, só o aviso criado, o `ROLLBACK_IRREVERSIBLE` e o `NEXT_ACTION_UNREGISTERED`, nessa ordem. `next_action` vazio.

### 3. `test_same_error_raised_twice_does_not_accumulate_warnings`
- **Valida:** os avisos do erro são trocados, e não somados.
- **Entrada:** a mesma instância de `BlockedActionError` levantada em duas execuções, cada uma com um `add_warning()` diferente.
- **Esperado:** depois da segunda, o erro traz só o aviso dela.

## CLI de ponta a ponta
Camada: contrato da borda, pela `main` e pela `main_agent`.

### 4. `test_json_unexpected_error_in_use_case_uses_default_context_and_state` (2 casos: `sdd --json` e `sdd_agent`)
- **Valida:** a exceção inesperada dentro do caso de uso responde com o comando chamado e sem os dados da execução.
- **Entrada:** ação `demo` com `outcome="crash"`, que falha depois de o estado `DEMO` ter sido lido.
- **Esperado:** saída `3`, um traceback só em `stderr` e o envelope completo, com `command` `demo`, `INTERNAL_ERROR`, `context` padrão e `state` neutro.

---

## Testes antigos que mudam de verdade
Os da seção 4 da `TASK.md`. "Erro" quer dizer: usa `pytest.raises` e verifica os mesmos campos no `ApplicationError`.

### `tests/application/base/use_case/test_use_case.py`
| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_use_case_non_neutral_state_fails_when_state_validator_is_missing` | Erro | Falha |
| `test_use_case_two_phase_state_validation_enforces_corrupted_before_blocked_and_uses_evaluated_snapshot` | Erro nos dois casos de falha | Falha |
| `test_use_case_translates_application_errors_preserving_status_metadata_and_warnings` | Erro; vira `test_application_errors_rise_with_metadata_context_state_and_warnings` | Falha |
| `test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging` | Sobe o mesmo objeto, `cmd1` é desfeito e o log tem só o aviso do rollback; vira `test_unexpected_exception_rises_unwrapped_with_rollback_warnings_in_log` | Falha |
| `test_unregistered_next_action_on_error_keeps_original_error` | Erro | Falha |
| `test_registered_next_action_on_error_is_kept` | Erro | Falha |
| `test_failure_after_success_undoes_only_its_own_commands` | A segunda execução usa `pytest.raises` | Falha |
| `test_warnings_do_not_leak_into_next_run` | Fica com a segunda execução que termina bem | Passa |
| O caso `fail` do teste acima | Vira `test_warnings_do_not_leak_into_next_failure`, com erro | Falha |
| `test_context_and_state_do_not_leak_into_next_run` | Erro na segunda execução | Falha |
| `test_resolve_context_application_errors_are_translated_to_execution_result` | Erro; vira `test_resolve_context_application_errors_rise_with_initial_state` | Falha |
| `test_resolve_context_unexpected_exception_returns_internal_error_with_logging` | Sobe o mesmo objeto e o caso de uso não escreve log; vira `test_resolve_context_unexpected_exception_rises_unwrapped` | Falha |
| `test_phase2_blocked_error_preserves_phase1_evaluated_state_snapshot` | Erro | Falha |
| `test_phase1_corrupted_error_keeps_initial_state_snapshot_and_skips_callback` | Erro nos dois casos de uso | Falha |
| `test_use_case_public_facades_export_all_contracts_and_preserve_app_exports` | Saem `LoggerPort`, `LoggerType`, `UseCaseErrorHandler`, `UseCaseLoggerFactory` e `ExecutionResultFactory` | Falha |
| Os dois `test_use_case_logger_factory_...` | Saem com o logger | - |

Nos outros testes do arquivo sai só o `logger=`.

### Outros arquivos
| Teste | O que muda | Na fase Red |
|---|---|---|
| `test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state` | Erro na primeira execução; perde o logger falso | Falha |
| `test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors` | `fail_error` traz um traceback em `stderr`; os outros, nada | Falha |
| `test_execution_result_factory_builds_ok_and_failure_results_with_defaults` | Sai com a factory | - |
| `test_result_protocol_defines_read_only_cli_agnostic_interface_and_structural_conformance` | Sai com o protocolo | - |
| `test_execution_result_model_defaults_immutability_and_separation_from_factory` | Perde a parte da factory; vira `test_execution_result_model_defaults_and_immutability` | Passa |
| `test_execution_result_inspection_helpers_with_and_without_errors_and_warnings` | Ficam `is_ok` e `has_warnings`; vira `test_execution_result_tells_success_and_warnings` | Passa |
| `test_public_facades_export_result_protocol_execution_result_and_factory_with_json_dump` | Fica `ExecutionResult`; vira `test_public_facades_export_execution_result_with_json_dump` | Passa |
| `test_json_result_formatter_accepts_custom_result_protocol_and_next_action_formatter` | Usa `ExecutionResult`; vira `test_json_result_formatter_uses_injected_next_action_formatter` | Passa |
| `test_result_status_exposes_exact_canonical_members` | Perde a asserção sobre `results.status` | Passa |
| Os de fachada em `test_container.py`, `test_orchestrator.py`, `test_context.py` e `test_commands.py` | Perdem os nomes removidos | Passa |

Os que passam só perdem referências ao que sai: o comportamento que verificam já existe.

**Só import e montagem do resultado:** `test_error_handling.py`, `test_action_registry.py`, `test_skill_registry.py`, `test_state_validator_port.py` e, em `tests/cli/`, `test_models.py`, `test_utils.py`, `test_error.py`, `test_formatters.py`, `test_parser.py`, `test_parsers.py`, `test_emitters.py`, `test_dispatchers.py`, `test_router.py` e `test_runner.py`. As asserções não mudam e eles continuam passando.

## O que já está coberto e não se repete
- **Bloqueio na fase 2 leva o estado da fase 1; falha na fase 1 ou em `_resolve_context` leva o inicial:** os testes reescritos acima.
- **Ctrl+C e `sys.exit()`:** `test_interruption_undoes_completed_commands_and_keeps_rising`, que só perde o `logger=`.
- **Avisos, contexto e estado do erro viram resposta:** `tests/cli/formatters/test_error.py`, da task 04.
- **Um traceback só no modo texto:** `test_text_unexpected_error_outside_use_case_names_the_command`, que passa pelo mesmo ponto de saída.
- **Nomes que saem do código:** o `grep` dos critérios da `TASK.md`.
