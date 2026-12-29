---
status: approved
task_type: task
spec_version: 1
depends_on:
  - 00_04_03_mover_para_application
allowed_existing_files:
  - src/py_sdd_toolkit/application/__init__.py
  - src/py_sdd_toolkit/application/base/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/__init__.py
  - src/py_sdd_toolkit/application/base/use_case/base.py
  - src/py_sdd_toolkit/application/base/use_case/error_handler.py
  - src/py_sdd_toolkit/application/base/use_case/next_action.py
  - src/py_sdd_toolkit/application/base/use_case/ports.py
  - src/py_sdd_toolkit/application/registry/actions/registry.py
  - src/py_sdd_toolkit/application/registry/skills/registry.py
  - tests/application/base/test_container.py
  - tests/application/base/use_case/test_use_case.py
  - tests/application/registry/actions/test_action_registry.py
  - tests/application/registry/skills/test_skill_registry.py
---

# Task 05: Próxima ação tolerante

## 1. Objetivo
Fazer uma próxima ação ou skill não registrada virar o aviso `NEXT_ACTION_UNREGISTERED`, sem mudar o status nem apagar o erro original (defeitos 2 e 3 da `IDEACAO.md`). A sugestão errada é falha de quem escreveu o caso de uso, e não do usuário.

A unidade é do tipo 6: a verificação da próxima ação, em `base/use_case/`, que nenhuma das unidades 1 a 5 cobre.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/base/use_case/next_action.py`: `NextActionValidator`, que hoje levanta erro.
- `src/py_sdd_toolkit/application/base/use_case/error_handler.py`: valida a próxima ação do erro e o perde quando ela é inválida.
- `src/py_sdd_toolkit/application/results/models/next_action.py`: `NextAction` já garante que ação externa exige humano.

## 3. Arquivos
```text
src/py_sdd_toolkit/application/
├── __init__.py                 # [A] saem os dois protocolos
├── base/
│   ├── __init__.py             # [A] idem
│   └── use_case/
│       ├── __init__.py         # [A] idem
│       ├── base.py             # [A] junta o aviso aos do resultado; usa os registros concretos
│       ├── error_handler.py    # [A] junta o aviso aos do erro
│       ├── next_action.py      # [A] devolve aviso em vez de levantar erro
│       └── ports.py            # [A] saem NextActionValidatorPort e SkillValidatorPort
└── registry/
    ├── actions/registry.py     # [A] sai validate_next_action, que repetia a regra de NextAction; as docstrings deixam de citar a validação
    └── skills/registry.py      # [A] sai validate_skill, que fica sem uso
tests/application/
├── base/
│   ├── test_container.py            # [A] lista de nomes da fachada
│   └── use_case/
│       ├── test_next_action.py      # [C] testes do NextActionValidator
│       └── test_use_case.py         # [A] ver a seção 4
└── registry/
    ├── actions/test_action_registry.py   # [A] ver a seção 4
    └── skills/test_skill_registry.py     # [A] ver a seção 4
```

## 4. Testes que mudam
| Teste | O que acontece | Por quê |
|---|---|---|
| `test_next_action_validation_failure_on_success_triggers_rollback_and_returns_blocked` | Reescrito, com nome novo: não há mais rollback nem `blocked` | Fixava o defeito 3 |
| `test_next_action_validation_runs_on_application_error_next_action` | Reescrito | Fixava o defeito 2 |
| `test_next_action_validator_accepts_none_unconfigured_registries_and_valid_next_action` | Vai para `test_next_action.py`, com o retorno novo | Muda o contrato |
| `test_action_registry_validates_internal_next_actions_and_satisfies_validator_port` e `test_action_registry_validates_external_next_actions_for_human_and_rejects_agent` | Saem | `validate_next_action` sai; `NextAction` já testa a regra |
| `test_skill_registry_registers_queries_lists_and_validates_skills` e `test_skill_registry_rejects_duplicate_registration_and_unknown_skills` | Perdem as linhas de `validate_skill`; o primeiro perde também o `_and_validates_skills` do nome | O método sai |
| `test_use_case_public_facades_export_all_contracts_and_preserve_app_exports` e `test_base_facade_exports_container_preserving_existing_base_and_app_exports` | Perdem os dois protocolos | Eles saem |

`_FakeActionRegistry` sai de `test_use_case.py`, porque imita `validate_next_action`. Os testes passam a usar o `ActionRegistry` real, com a ação registrada.

## 5. Snippets

**Verificação.** Devolve a próxima ação e os avisos. Se algo não está registrado, a ação sai vazia e há um aviso para cada item que falta: com a ação e a skill erradas, saem os dois. Sem registro configurado, nada é verificado, como hoje. `_find_unregistered()` só chama as duas verificações e junta os avisos; cada regra fica no seu método.

```python
class NextActionValidator:
    def __call__(
        self, next_action: NextAction | None
    ) -> tuple[NextAction | None, tuple[WarningItem, ...]]:
        if next_action is None:
            return None, ()
        warnings = self._find_unregistered(next_action)
        return (None if warnings else next_action), warnings

    def _find_unregistered(self, next_action: NextAction) -> tuple[WarningItem, ...]:
        checks = (self._check_action(next_action), self._check_skill(next_action.skill))
        return tuple(warning for warning in checks if warning is not None)

    def _check_action(self, next_action: NextAction) -> WarningItem | None:
        if self._action_registry is None or next_action.is_external:
            return None
        if self._action_registry.has(next_action.action):
            return None
        return self._build_warning("ação", next_action.action)

    def _check_skill(self, skill: SkillDescriptor | None) -> WarningItem | None:
        if self._skill_registry is None or skill is None:
            return None
        if self._skill_registry.has(skill.name):
            return None
        return self._build_warning("skill", skill.name)

    def _build_warning(self, kind: str, name: str) -> WarningItem:
        return WarningItem(
            code="NEXT_ACTION_UNREGISTERED",
            message=f"Próxima ação omitida: a {kind} '{name}' não está registrada.",
            target=name,
        )
```

**No sucesso.** `BaseUseCase._execute_action()` soma os avisos só no resultado. Eles não entram em `self._warnings`, que vive na instância e os levaria para a próxima execução.

```python
output = self._execute(input_dto)
next_action, extra = self._next_action_validator(self._build_next_action(output))
return ExecutionResultFactory.ok(
    action=self.action,
    data=output,
    warnings=(*self._warnings, *extra),
    next_action=next_action,
    context=context,
    state=self._state_snapshot,
)
```

`_build_and_validate_next_action()` sai, porque a chamada cabe em uma linha.

**No erro.** `UseCaseErrorHandler` soma os avisos aos que recebeu e segue com o erro original.

```python
next_action, extra = self._next_action_validator(exc.next_action)
warnings = (*warnings, *extra)
```

## 6. Critérios de conclusão
- [ ] Ação não registrada e skill não registrada: próxima ação vazia e um aviso `NEXT_ACTION_UNREGISTERED`, com o nome em `target`.
- [ ] Ação e skill não registradas ao mesmo tempo: dois avisos, primeiro o da ação e depois o da skill.
- [ ] Ação externa não é procurada no registro.
- [ ] No sucesso, o status continua `ok`, os dados ficam e nenhum comando é desfeito.
- [ ] No erro, código, mensagem e status originais ficam, com o aviso junto dos de rollback.
- [ ] `grep -rnE "validate_next_action|validate_skill|NextActionValidatorPort|SkillValidatorPort" src tests` sai vazio.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 7. A conferir
`SkillRegistry.validate_skill` não está na tabela 3.3 da `IDEACAO.md`. Ele sai porque só o validador antigo o chamava.
