---
approved: true
spec_version: 9
base_commit: "4de75fbc4b97bd0fcacf337f960467f5ff83ecb9b44ab77c8d337a072e17f2a6"
---

# Review: 01_contratos_cli

## Bugfixes

### Integração
- [x] B1. No modo humano textual (`sdd <action>` sem `--json`), resultados com erro retornados por `BaseUseCase.run()` (`status` `BLOCKED`/`CORRUPTED`/`ERROR`) passam por `CliResultEmitter.emit_result()` e são escritos em `stdout` via `binding.render` em vez de `stderr` via `error_formatter` (`src/py_sdd_toolkit/cli/router/emitters/emitter.py:33-42`, `src/py_sdd_toolkit/cli/router/dispatchers/human.py:61-69`)

### Ciclo de Vida e Contrato
- [x] B2. `BaseUseCase.run()` chama `self._resolve_context(input_dto)` fora do bloco `try/except`, deixando exceções de resolução de contexto escaparem sem conversão para `ExecutionResult` (`src/py_sdd_toolkit/app/base/use_case/base.py:170-176`)
- [x] B3. `StatePreconditionValidator.__call__()` descarta o `AbstractState` retornado na Fase 1 (`validate_invariants`), fazendo com que bloqueios da Fase 2 (`assert_preconditions`) retornem `ExecutionResult` com `NeutralState` em vez do estado real avaliado (`src/py_sdd_toolkit/app/base/use_case/state_validator.py:41-43`, `src/py_sdd_toolkit/app/base/use_case/base.py:185`)

### Segurança
- [x] B4. `NextActionFormatter._format_agent_command()` interpola o payload JSON diretamente entre aspas simples (`--input '{payload}'`) sem `shlex.quote(payload)`, quebrando o comando ou expondo injeção de shell quando algum parâmetro contiver apóstrofo `'` (`src/py_sdd_toolkit/cli/formatters/next_action.py:37-40`)

## Refatoração

### Arquitetura
- [x] R1. Dependência cíclica de inicialização entre subpacotes de `app/` (`error_handling` -> `results` -> `registry.skills` -> `error_handling`), mascarada por ordenação frágil (`# isort: split`) na fachada (`src/py_sdd_toolkit/app/__init__.py:25-28`)
- [x] R2. `ActionDescriptor.orchestrator_factory` usa `Callable[[Any], BaseOrchestrator[Any, Any]]` em vez de tipar a fronteira com `SharedContext` via `TYPE_CHECKING` (`src/py_sdd_toolkit/app/registry/actions/models.py:23`)
- [x] R3. Espelhamento `tests/` vs `src/py_sdd_toolkit/` quebrado entre camadas: testes unitários de `app/bootstrap.py` (`SharedContextFactory`) e de todo o subpacote `cli/runner/` concentram-se em `tests/test_main.py` em vez de `tests/app/` e `tests/cli/runner/` (`tests/test_main.py:124-394`)
- [x] R4. Espelhamento parcial de subpacote em `tests/app/`: testes de `src/py_sdd_toolkit/app/base/container.py` (`BaseContainer`) residem em `tests/app/test_context_and_container.py` em vez de `tests/app/base/` (`tests/app/test_context_and_container.py:189-258`)
- [x] R5. Referência de testes diverge da arquitetura normativa ao citar `InvalidWorkflowStateError`, `CorruptedWorkflowStateError` e envelope JSON ACI de 8 chaves em vez de `BlockedActionError`, `CorruptedStateError` e 10 chaves (`docs/references/testing.md:53`)

### Código Morto e Simplicidade
- [x] R6. `UseCaseLoggerFactory._assert_logger_type()` e o repasse de `logger_type` para `_configure_stderr`/`_configure_null`/`_configure_propagate` são código redundante/inalcançável após o despacho exato pelo dicionário `builders` (`src/py_sdd_toolkit/app/base/use_case/logger.py:45-86`)
- [x] R7. `CliActionExecutor` realiza lookup duplicado de `self._action_registry.get(action_name)` em `_build_input_dto` e `_execute_action` na mesma invocação (`src/py_sdd_toolkit/cli/router/executor.py:52,63`)
