---
status: draft
task_type: chore
spec_version: 5
depends_on:
  - 00_04_12_falha_ao_escrever_erro
allowed_existing_files:
  - guidelines/project/architecture.md
---

# Task 13: Composer repassa o contexto

## 1. Objetivo
Resolver o R3 do [REVIEW.md](../../REVIEW.md): dizer no `architecture.md` que o composer precisa passar ao caso de uso os registros e o validador do `SharedContext`. Hoje o documento não diz, e o `init` vai segui-lo. Nenhum código muda.

## 2. Código relacionado
- `guidelines/project/architecture.md:76`: a regra do `BaseComposer`, que ganha a informação.
- `src/py_sdd_toolkit/application/base/use_case/base.py:54`: os parâmetros do `__init__` de `BaseUseCase`, todos opcionais. Por isso, nem o `mypy` acusa o esquecimento.
- `src/py_sdd_toolkit/application/base/use_case/next_action.py:38`: sem o registro, a checagem é pulada em silêncio.
- `src/py_sdd_toolkit/application/base/use_case/state_validator.py:44`: sem o validador, a ação com pré-condição levanta `InternalApplicationError`.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] seção 4, "Contexto e composição"
```

## 4. Conteúdo
Depois da regra do `BaseComposer`, entra:

> - `build()` passa ao caso de uso `state_validator`, `action_registry` e `skill_registry` do contexto. Os três são opcionais no `__init__`, então o `mypy` não acusa o esquecimento. Sem um registro, a próxima ação ou skill não registrada sai na resposta sem o aviso `NEXT_ACTION_UNREGISTERED`. Sem o validador, a ação que declara `required_states` falha com erro interno.

Com o exemplo:

```python
# guidelines/project/architecture.md
class InitComposer(BaseComposer[InitInput, InitOutput]):
    use_case = InitUseCase

    def build(self) -> InitUseCase:
        return InitUseCase(
            state_validator=self._context.state_validator,
            action_registry=self._context.action_registry,
            skill_registry=self._context.skill_registry,
        )
```

No documento, o bloco entra sem o comentário de caminho.

## 5. Critérios de conclusão
- [ ] A seção 4 diz que `build()` repassa os três itens e o que acontece sem os registros e sem o validador.
- [ ] Os nomes do exemplo batem com `BaseUseCase.__init__` e `SharedContext`.
- [ ] `git diff` da task só mostra o `architecture.md`, fora de `specs/`.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.
