---
status: done
task_type: chore
spec_version: 1
depends_on: []
allowed_existing_files:
  - guidelines/project/architecture.md
  - guidelines/project/testing.md
---

# Task 01: Documentos do projeto

## 1. Objetivo
Completar os dois documentos do projeto, descrevendo o alvo da seção 4 da [SPEC.md](../../SPEC.md). As tasks seguintes consultam os documentos, e o `init` os terá como exemplo. Nenhum código muda.

## 2. Código relacionado
- `guidelines/project/architecture.md:20` e `guidelines/project/testing.md:15`: as seções "Ainda sem definição", que saem.
- `guidelines/py_sdd_toolkit/architecture_standard/README.md`, `application_layer.md` e `guidelines/py_sdd_toolkit/testing_standard.md`: o que os dois estendem. Não repita regra que já está lá.
- `git show d7efe6f:guidelines/project/architecture.md`: a versão antiga, só como fonte de invariantes.

## 3. Arquivos
```text
guidelines/project/
├── architecture.md   # [A] contratos, invariantes e wiring; aviso de transição no topo
└── testing.md        # [A] sandboxes, contratos da CLI e de application/, fixture única
```

## 4. Conteúdo

### `architecture.md`
Aviso no topo, que sai na task 10:

> `src/` e `tests/` ainda estão em transição para os documentos do projeto (este e o `testing.md`), pela spec `00_04_refatoracao_application`. Em caso de diferença, valem os documentos.

| Seção | O que diz |
|---|---|
| 1. O que o projeto é | Como hoje |
| 2. Contrato da CLI | O de hoje, mais: comandos e entrada (`--input`, pipe, `{}`), stream de cada resposta, tabela do campo `command` no erro e quando há traceback |
| 3. `cli/` por dentro | Papel de `runner/`, `parser/`, `formatters/`, `utils/` e `models.py`; roteiro único da seção 3 da `SPEC.md`; um ponto de captura |
| 4. `application/` por dentro | Os contratos e invariantes abaixo |
| 5. Registrar uma ação | Os dois arquivos de wiring, com o exemplo da seção 4.5 da `SPEC.md` |

Invariantes da seção 4:

| Parte | Invariante |
|---|---|
| `context.py`, `bootstrap.py` | Um `SharedContext` novo por chamada, sem global; `bootstrap.py` é o único lugar que registra ações |
| `base/` | `BaseComposer.build()` devolve o caso de uso pronto. `run()` é `@final`, só devolve sucesso e não guarda nada na instância. O que é da execução vive em `UseCaseExecution`, inclusive os avisos de `add_warning()` |
| `base/`, na falha | Em qualquer falha, inclusive Ctrl+C, `run()` desfaz os comandos em ordem inversa e deixa o erro subir. O `ApplicationError` leva `context`, `state` e avisos, com os do rollback. Nas outras exceções, os avisos de rollback vão só para o log |
| `commands/` | Só se desfaz o comando que terminou. O que falha no meio limpa o próprio rastro. O comando nasce dentro de `_execute` |
| `error_handling/` | `ApplicationError` -> `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError`, cada uma com seu status. A exceção de um submódulo herda de uma delas. Outra exceção é inesperada e sobe como está |
| `results/` | `ok` não tem `error`; os outros status exigem. Ação externa exige `actor=human`. Nada aqui conhece `exit_code` nem `schema_version` |
| `state/` | Duas fases: `validate_invariants` levanta `CorruptedStateError`; `assert_preconditions`, `BlockedActionError`. Com `required_states = (NeutralState,)`, que é o padrão, o validador não é chamado, e a ação não detecta estado corrompido. O estado do fluxo é derivado do Git e dos artefatos a cada execução, sem arquivo de estado paralelo |
| `registry/` | Nome repetido é erro interno. Próxima ação não registrada vira o aviso `NEXT_ACTION_UNREGISTERED` |
| Log | `logging.getLogger(__name__)`, sem configurar handler |

### `testing.md`
| Seção | O que diz |
|---|---|
| 1. Sandboxes | Como hoje |
| 2. Contratos da CLI | O de hoje, mais: teste de ponta a ponta entra por `main` ou `main_agent`, e cobre `stdout`, `stderr` e exit code juntos |
| 3. Contratos de `application/` | Erro se verifica com `pytest.raises` e pelos campos do `ApplicationError`. Todo caso de uso com comando testa o rollback. Estado em duas fases usa um validador falso |
| 4. Ação de teste | Uma só, na fixture `run_cli` de `tests/conftest.py`. Mudança de contrato altera a fixture, não as asserções |

## 5. Critérios de conclusão
- [x] As seções acima existem, e os contratos batem com a seção 4 da `SPEC.md`.
- [x] `grep -nE "Ainda sem definição|Versão mínima" guidelines/project/*.md` sai vazio.
- [x] O aviso de transição está só no topo do `architecture.md`.
- [x] Os dois declaram o padrão que estendem, e nenhum link relativo está quebrado.
- [x] `git diff --stat` lista só os dois arquivos, a `TASK.md` e o painel da `SPEC.md`.
