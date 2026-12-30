---
status: approved
task_type: task
spec_version: 1
depends_on:
  - 00_04_04_resposta_de_erro_unica
  - 00_04_06_execucao_sem_estado
allowed_existing_files:
  - src/py_sdd_toolkit/application/__init__.py
  - src/py_sdd_toolkit/application/base/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/base.py
  - src/py_sdd_toolkit/application/base/use_case/error_handler.py
  - src/py_sdd_toolkit/application/base/use_case/logger.py
  - src/py_sdd_toolkit/application/base/use_case/ports.py
  - src/py_sdd_toolkit/application/results/__init__.py
  - src/py_sdd_toolkit/application/results/execution.py
  - src/py_sdd_toolkit/application/results/factory.py
  - src/py_sdd_toolkit/application/results/protocol.py
  - src/py_sdd_toolkit/application/results/status.py
  - src/py_sdd_toolkit/cli/models.py
  - src/py_sdd_toolkit/cli/utils/exit_code.py
  - src/py_sdd_toolkit/cli/formatters/error.py
  - src/py_sdd_toolkit/cli/formatters/human.py
  - src/py_sdd_toolkit/cli/formatters/json.py
  - src/py_sdd_toolkit/cli/formatters/models.py
  - src/py_sdd_toolkit/cli/router/executor.py
  - src/py_sdd_toolkit/cli/router/ports.py
  - src/py_sdd_toolkit/cli/router/dispatchers/agent.py
  - src/py_sdd_toolkit/cli/router/emitters/emitter.py
  - tests/application/**
  - tests/cli/**
---

# Task 07: O erro sobe do caso de uso

## 1. Objetivo
`run()` passa a devolver só sucesso. Na falha, desfaz os comandos, preenche `context`, `state`, avisos e próxima ação no `ApplicationError` e o deixa subir. Outra exceção sobe como está. Quem monta a resposta é a `cli/`, desde a task 04.

Com isso ficam sem uso, e saem: `UseCaseErrorHandler`, o logger próprio, `ExecutionResultFactory`, `ResultProtocol`, `results/status.py` e três auxiliares de `ExecutionResult`. A unidade é do tipo 6: o contrato de resultado e erro de `application/base/`.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/use_case/base.py`: `run()` e `_handle_error()`, da task 06.
- `src/py_sdd_toolkit/cli/formatters/error.py`: `build_error_result()`, que já lê os campos novos.
- `src/py_sdd_toolkit/application/results/execution.py`: `ExecutionResult`, com a regra "ok sem erro", que fica.

## 3. Arquivos
```text
src/py_sdd_toolkit/
├── application/
│   ├── __init__.py              # [A] saem os nomes removidos
│   ├── base/
│   │   ├── __init__.py          # [A] idem
│   │   └── use_case/
│   │       ├── __init__.py      # [A] idem
│   │       ├── base.py          # [A] run() deixa o erro subir; saem logger e logger_type
│   │       ├── error_handler.py # [D] a cli/ monta a resposta
│   │       ├── logger.py        # [D] logging direto
│   │       └── ports.py         # [D] só restava LoggerPort
│   └── results/
│       ├── __init__.py          # [A] ResultStatus vem de enums; saem factory e protocolo
│       ├── execution.py         # [A] saem has_errors, has_error_code e violation_rules
│       ├── factory.py           # [D] sem uso
│       ├── protocol.py          # [D] espelhava ExecutionResult
│       └── status.py            # [D] só reexportava
└── cli/
    ├── models.py, utils/exit_code.py          # [A] ResultStatus vem de application/enums.py
    ├── formatters/error.py                    # [A] idem, só o import
    ├── formatters/{human,json,models}.py      # [A] ResultProtocol vira ExecutionResult
    └── router/
        ├── executor.py, ports.py              # [A] idem
        ├── emitters/emitter.py                # [A] idem
        └── dispatchers/agent.py               # [A] schema monta ExecutionResult direto
tests/
├── application/   # [A] ver a seção 4
└── cli/           # [A] ver a seção 4
```

## 4. Testes que mudam
A lista usa `**` porque quase todo arquivo de teste importa `ExecutionResultFactory`, `ResultProtocol` ou `results.status`. Nesses, só o import e a montagem do resultado mudam. Os que mudam de verdade:

| Teste | O que acontece |
|---|---|
| Em `test_use_case.py`, os que executam uma falha, inclusive `test_failure_after_success_undoes_only_its_own_commands`, `test_warnings_do_not_leak_into_next_run` e `test_context_and_state_do_not_leak_into_next_run`, que não olham `result.status` | Passam a usar `pytest.raises` e a verificar os mesmos campos no erro |
| `test_orchestrator_creates_fresh_use_case_per_execution_without_residual_state` | A primeira execução passa a usar `pytest.raises`, com o aviso verificado no erro; perde o logger falso |
| `test_use_case_translates_unexpected_exception_to_internal_error_with_rollback_and_logging` e `test_resolve_context_unexpected_exception_returns_internal_error_with_logging` | Verificam que sobe a mesma exceção; os avisos de rollback ficam no log |
| `test_use_case_logger_factory_configures_stderr_null_propagate_and_avoids_duplicate_handlers` e `test_use_case_logger_factory_rejects_unsupported_logger_type` | Saem com o logger |
| `test_execution_result_factory_builds_ok_and_failure_results_with_defaults` e `test_result_protocol_defines_read_only_cli_agnostic_interface_and_structural_conformance` | Saem com a factory e o protocolo |
| `test_execution_result_model_defaults_immutability_and_separation_from_factory`, `test_execution_result_inspection_helpers_with_and_without_errors_and_warnings` e `test_public_facades_export_result_protocol_execution_result_and_factory_with_json_dump` | Perdem o que é da factory, do protocolo e dos auxiliares |
| `test_result_status_exposes_exact_canonical_members`, `test_error_handling_public_facade_excludes_domain_exceptions_and_circular_imports` e os testes de fachada que listam nomes removidos | Perdem `results.status` e esses nomes |
| `test_json_result_formatter_accepts_custom_result_protocol_and_next_action_formatter` | Passa a usar `ExecutionResult`; continua testando o formatador injetado |
| `test_human_json_and_agent_modes_emit_single_aci_envelope_on_stdout_for_use_case_errors` | O caso `fail_error` levanta `RuntimeError`, então `stderr` passa a trazer o traceback |

## 5. Snippets

**`run()`.** Um `except` só, para desfazer em qualquer falha. Ctrl+C (`KeyboardInterrupt`) e `sys.exit()` (`SystemExit`) aparecem pelo nome, como na task 06, porque não herdam de `Exception`. Só `ApplicationError` recebe os dados da execução.

```python
@final
def run(self, input_dto: TInput) -> ExecutionResult[TOutput]:
    execution = UseCaseExecution(state=self._initial_state.to_snapshot())
    try:
        return self._run_steps(input_dto, execution)
    except (Exception, KeyboardInterrupt, SystemExit) as exc:
        execution.rollback()
        if isinstance(exc, ApplicationError):
            self._fill_error_from_execution(exc, execution)
        raise
```

**Dados no erro.** Vem depois do rollback, para levar também os avisos dele. Os campos são trocados, e não somados: a mesma exceção levantada duas vezes não acumula avisos.

```python
def _fill_error_from_execution(self, error: ApplicationError, execution: UseCaseExecution) -> None:
    error.next_action, warnings = self._check_next_action(error.next_action)
    error.context = execution.context
    error.state = execution.state
    error.warnings = (*execution.warnings, *warnings)
```

**Sucesso.** Sem a factory, `_run_steps()` monta o resultado.

```python
return ExecutionResult[TOutput](
    status=ResultStatus.OK,
    action=self.action,
    data=output,
    warnings=(*execution.warnings, *warnings),
    next_action=next_action,
    context=execution.context,
    state=execution.state,
)
```

Para detalhar: o `__init__` do `BaseUseCase` sem logger e a resposta de `schema` no dispatcher.

## 6. Critérios de conclusão
- [ ] Falha com `ApplicationError` desfaz os comandos em ordem inversa e sobe o mesmo erro, com `context`, `state` e avisos (os de `add_warning()`, os do rollback e o de próxima ação).
- [ ] Bloqueio na fase 2 leva o estado lido na fase 1. Falha em `_resolve_context` ou na fase 1 leva o estado inicial.
- [ ] Exceção inesperada sobe a mesma, sem embrulho, com os avisos de rollback no log.
- [ ] A mesma exceção levantada em duas execuções não acumula avisos.
- [ ] Pela CLI, a exceção inesperada responde com o comando chamado e com `context` e `state` no valor padrão, com um traceback só em `stderr`.
- [ ] `grep -rnE "UseCaseErrorHandler|UseCaseLoggerFactory|LoggerType|LoggerPort|ExecutionResultFactory|ResultProtocol|has_errors|has_error_code|violation_rules|results\.status" src tests` sai vazio.
- [ ] Os testes da task 02 passam sem mudar asserção. `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
