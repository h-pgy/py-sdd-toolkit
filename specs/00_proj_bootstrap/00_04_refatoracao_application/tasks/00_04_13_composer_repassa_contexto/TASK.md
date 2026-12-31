---
status: approved
task_type: task
spec_version: 6
depends_on:
  - 00_04_12_falha_ao_escrever_erro
allowed_existing_files:
  - guidelines/project/architecture.md
  - src/py_sdd_toolkit/application/base/use_case/base.py
  - tests/conftest.py
  - tests/application/base/test_composer.py
  - tests/application/base/use_case/test_use_case.py
  - tests/application/test_context.py
  - tests/application/registry/actions/test_action_registry.py
  - tests/cli/runner/test_runner.py
---

# Task 13: Composer repassa o contexto

## 1. Objetivo
Resolver o R3 do [REVIEW.md](../../REVIEW.md). A unidade é a base dos casos de uso, `application/base/` (tipo 6: é contrato compartilhado, fora das outras unidades).

- **Hoje:** `state_validator`, `action_registry`, `skill_registry` e `initial_state` são opcionais em `BaseUseCase.__init__`. Se o composer esquece um registro, a checagem de `NEXT_ACTION_UNREGISTERED` é pulada em silêncio.
- **Depois:** os quatro são obrigatórios. Esquecer um é erro no `mypy` e `TypeError` na montagem. Quem não tem um deles passa `None` de propósito; em `initial_state`, `None` vale `NeutralState()`, como hoje.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/use_case/base.py:54`: o `__init__` que muda.
- `src/py_sdd_toolkit/application/context.py:29`: os campos do `SharedContext`, que continuam opcionais. O tipo é o mesmo, então o composer os repassa sem conversão. `initial_state` não vem dele.
- `tests/application/test_context.py:38`: caso de uso que já repassa os três do contexto. Serve de modelo; falta só `initial_state`.
- `guidelines/project/architecture.md:76`: a regra do `BaseComposer`.

## 3. Arquivos
```text
guidelines/project/architecture.md               # [A] seção 4, "Contexto e composição": regra e exemplo
src/py_sdd_toolkit/application/base/use_case/
└── base.py                                      # [A] quatro parâmetros sem valor padrão
tests/
├── conftest.py                                  # [A] a ação `demo` passa os quatro
├── application/
│   ├── test_context.py                          # [A] passa `initial_state`
│   ├── base/
│   │   ├── test_composer.py                     # [A] passa os quatro
│   │   └── use_case/test_use_case.py            # [A] testes novos; os casos de uso de teste passam os quatro
│   └── registry/actions/test_action_registry.py # [A] passa os quatro
└── cli/runner/test_runner.py                    # [A] passa os quatro
```

## 4. Testes que mudam
Nos seis arquivos de teste da seção 3, muda só a montagem dos casos de uso, que hoje conta com o valor padrão. Nenhuma asserção muda.

## 5. Snippets

**Parâmetros obrigatórios.** Sai só o valor padrão. O tipo continua aceitando `None`, porque uma ação sem pré-condição não precisa de validador. `_build_initial_state` não muda: continua trocando `None` por `NeutralState()`.

```python
# src/py_sdd_toolkit/application/base/use_case/base.py
    def __init__(
        self,
        *,
        state_validator: StateValidatorPort | None,
        action_registry: ActionRegistry | None,
        skill_registry: SkillRegistry | None,
        initial_state: AbstractState | None,
    ) -> None: ...   # o corpo não muda
```

**Documento.** Depois da regra do `BaseComposer`, entram a regra abaixo e o exemplo, que vai para o documento sem o comentário de caminho:

> - `build()` passa ao caso de uso `state_validator`, `action_registry` e `skill_registry` do contexto. `initial_state` não vem do contexto: `None` vale `NeutralState()`. Os quatro são obrigatórios; quem não tem um deles passa `None`. O caso de uso com `__init__` próprio também os recebe e os repassa a `super().__init__()`.

```python
# guidelines/project/architecture.md
class InitComposer(BaseComposer[InitInput, InitOutput]):
    use_case = InitUseCase

    def build(self) -> InitUseCase:
        return InitUseCase(
            state_validator=self._context.state_validator,
            action_registry=self._context.action_registry,
            skill_registry=self._context.skill_registry,
            initial_state=None,
        )
```

Para detalhar: como os casos de uso de teste passam os quatro sem repetição.

## 6. Critérios de conclusão
- [ ] Montar um caso de uso sem `state_validator`, sem `action_registry`, sem `skill_registry` ou sem `initial_state` levanta `TypeError` com o nome do que falta (um teste, quatro casos).
- [ ] O `mypy` acusa a falta de cada um dos quatro: o teste acima usa `# type: ignore[call-arg]`, que o `mypy --strict` recusa se sobrar.
- [ ] Com os quatro em `None`, a ação sem pré-condição roda e devolve `ok`, com o estado neutro.
- [ ] As asserções dos testes que já existem não mudam.
- [ ] A seção 4 do `architecture.md` traz a regra e o exemplo, com os nomes de `BaseUseCase.__init__` e `SharedContext`.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
