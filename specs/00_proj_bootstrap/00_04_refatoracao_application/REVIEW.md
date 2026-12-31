---
status: approved
reviewed_commit: "69b14c3cb5354e4942797d6960707e1a65e693b9cc55cc0333c1e49eeb394da5"
---

# Review: 00_04_refatoracao_application

## Critérios de aceite
1. atendido: `architecture.md` e `testing.md` completos, e a busca por "transição", "Versão mínima" e "Ainda sem definição" sai vazia.
2. atendido: `tests/test_main.py`, com a ação `demo` da fixture `run_cli`; entrou no commit `65d2f58`, antes do `32807a1`, que moveu `src/`.
3. atendido: `app/` não existe em `src/` nem em `tests/`, e a busca por `py_sdd_toolkit.app` sai vazia.
4. atendido: a busca em `src/` pelos nomes que saem não acha nenhum.
5. atendido: `test_use_case.py:668`, `:679`, `:688` e `:806`.
6. atendido: `test_use_case.py:698` e `:719` (`ApplicationError`) e `:481` (exceção inesperada).
7. atendido: `test_use_case.py:768`.
8. atendido: `test_use_case.py:556` (sucesso) e `:588` (erro).
9. atendido: `test_use_case.py:798` (sucesso) e `:719` (erro).
10. atendido: testes de `command` e de falha no contexto em `test_main.py`, e `test_runner.py:255`.
11. atendido: `test_agent_blocks_invalid_bytes_in_stdin`, `test_human_blocks_arguments_of_action_without_binding` e `test_agent_with_closed_stdin_runs_with_empty_input`.
12. atendido: só `CliRunner._respond` converte exceção em resposta, e o `match` do modo está em `CliRunner.run`. O segundo `except`, em `_write_error`, só protege a escrita desse mesmo ponto (correção do B1).
13. atendido: os três `__init__.py` têm 0 linhas.
14. atendido: script sobre todo o `src/`, sem marcador fora do topo, repetido ou com caminho inexistente.
15. atendido: `test_action_registry.py:189` e `:219`; em arquivo temporário, o `mypy` acusou `input_model` e composer trocados.
16. atendido: `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam; só mudou o mínimo do Pydantic, autorizado na task 11.
17. atendido: `test_action_registry.py:375` e `:396`, e `test_agent_blocks_unknown_input_key`; conferido também com lista, dicionário, `TypedDict` e dataclass internos.
18. atendido: `test_use_case.py:268` (`TypeError`, um caso por parâmetro); em arquivo temporário, o `mypy` acusou a falta dos quatro e aceitou `None`.

## Bugfixes
- [x] B1. Regressão: se a escrita da resposta de erro falha, a exceção escapa da CLI, sem envelope e com saída `1`, igual a `BLOCKED`; antes da spec saía `INTERNAL_ERROR` com `3`. Reproduzido com `stdout` em ASCII, byte inválido no nome da ação e `Path` em `next_action.params` de um erro (`src/py_sdd_toolkit/cli/runner/runner.py:139`) -> 00_04_12

## Refatoração
- R1. Recusado pelo usuário em 31/12/2026, fica como está: `_build_initial_state`, `_build_state_precondition_validator` e `_build_next_action_validator` só repassam argumentos, e o padrão `NeutralState()` se repete em `StatePreconditionValidator._resolve_initial_state` (`src/py_sdd_toolkit/application/base/use_case/base.py:71`)
- R2. Descartado: `__call__` que chama método privado com nome descritivo segue `functions_and_methods.md:10`.
- [x] R3. O `architecture.md` não diz que o composer precisa passar os registros e o validador do `SharedContext` ao caso de uso; sem os registros, a checagem de `NEXT_ACTION_UNREGISTERED` é pulada em silêncio, e o `init` seguirá esse documento (`guidelines/project/architecture.md:76`) -> 00_04_13

Cobertura da arquitetura: 16 OK, 1 violação (R1), 15 N/A. Não conferido: nada.
