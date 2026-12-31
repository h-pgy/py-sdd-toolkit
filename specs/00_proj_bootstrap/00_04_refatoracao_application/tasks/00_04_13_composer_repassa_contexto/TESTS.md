---
status: locked
---

# Plano de Testes — Task 13: Composer repassa o contexto

- **Total:** 1 teste novo, com 4 casos, em `tests/application/base/use_case/test_use_case.py`. Nos seis arquivos da seção 3 da `TASK.md`, os testes antigos mudam só na montagem.
- **Fase Red:** falham só os 4 casos do teste novo, porque hoje a montagem incompleta é aceita. Os antigos continuam passando, antes e depois da implementação.
- **Linter na fase Red:** o `mypy` acusa 4 `unused-ignore`, um por caso do teste novo. É o esperado: com o valor padrão ainda lá, não há falta a ignorar. Somem com a implementação.
- **Código em `src/` nesta etapa:** nenhum. Tirar o valor padrão já é a implementação inteira, então `base.py` fica para a etapa 5, junto com o `architecture.md`.

---

## Teste novo
Camada: `application/`, contrato da base, sem doubles.

### 1. `test_use_case_without_a_dependency_cannot_be_built` (4 casos: `state_validator`, `action_registry`, `skill_registry` e `initial_state`)
- **Valida:** esquecer um dos quatro parâmetros é erro na montagem, e não uma checagem pulada em silêncio.
- **Entrada:** um caso de uso que herda direto de `BaseUseCase`, sem `__init__` próprio, montado com três dos quatro em `None`. Cada caso escreve a chamada por extenso, com `# type: ignore[call-arg]`, para o `mypy` conferir os quatro.
- **Esperado:** `TypeError` com o nome do parâmetro que falta.

## Montagem dos testes antigos
Nenhuma asserção muda.

### `test_use_case.py`
- **Sem repetição:** uma base só do arquivo, `_StandaloneUseCase`, herda de `BaseUseCase` e tem os quatro com `None` como padrão, repassados a `super().__init__()`. Os casos de uso do arquivo trocam a classe de que herdam, e as chamadas ficam como estão.
- **Não usam essa base:** o teste novo, que precisa do contrato real, e `test_base_use_case_enforces_abstract_contract`.
- **`test_base_use_case_enforces_abstract_contract`:** passa os quatro em `None`. Sem isso, o `TypeError` da falta de parâmetro o faria passar mesmo que a classe deixasse de ser abstrata.

### Os outros cinco
| Arquivo | O que passa a repassar |
|---|---|
| `tests/conftest.py` | A ação `demo` recebe o contexto e repassa os três dele, com `initial_state=None`, como a regra nova pede |
| `tests/application/test_context.py` | Acrescenta `initial_state=None` |
| `tests/application/base/test_composer.py` | Os quatro em `None` |
| `tests/application/registry/actions/test_action_registry.py` | Os quatro em `None`, em `_DummyUseCase` (que ganha `__init__`; duas classes herdam dele) e em `_GreetUseCase` |
| `tests/cli/runner/test_runner.py` | Os quatro em `None`. Não repassa os registros: a próxima ação sugerida ali não está registrada, e a checagem mudaria as respostas esperadas |

## O que já está coberto e não se repete
- **Com os quatro em `None`, a ação roda e devolve `ok` com o estado neutro:** primeira metade de `test_use_case_neutral_state_executes_without_validator_and_resolves_context`, que passa a montar com os quatro em `None`.
- **Registro repassado gera `NEXT_ACTION_UNREGISTERED`:** `test_unregistered_next_action_on_success_keeps_result_and_commands`.
- **Regra e exemplo do `architecture.md`:** conferidos por leitura na implementação.
