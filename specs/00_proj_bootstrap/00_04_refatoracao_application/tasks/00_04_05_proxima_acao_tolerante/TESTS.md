---
status: locked
---

# Plano de Testes — Task 05: Próxima ação tolerante

- **Arquivos:** `tests/application/base/use_case/test_next_action.py` (novo, 6 testes) e `tests/application/base/use_case/test_use_case.py` (4 testes).
- **Total:** 10 testes, 14 casos com a parametrização.
- **Fase Red:** os testes 1 a 9 falham, e também o das fachadas de `use_case`, que perde os dois protocolos. O 10 é de comportamento que já existe e passa de primeira; a **quebra** que prova que ele detecta o erro está descrita nele.
- **Doubles:** nenhum para os registros. Os testes usam `ActionRegistry` e `SkillRegistry` reais, com uma ação e uma skill registradas.

**Aviso esperado** quer dizer comparar o `WarningItem` inteiro: código `NEXT_ACTION_UNREGISTERED`, a mensagem da `TASK.md` e o nome que falta em `target`.

---

## Verificação (`NextActionValidator`)
Camada: unitário de `application/base/use_case/`. Todos comparam o par devolvido, próxima ação e avisos, com o esperado.

### 1. `test_no_next_action_returns_nothing_to_warn`
- **Valida:** sem sugestão, não há o que verificar.
- **Entrada:** `None`, com os dois registros configurados.
- **Esperado:** próxima ação vazia e nenhum aviso.

### 2. `test_registered_next_action_is_kept` (2 casos)
- **Valida:** o que está registrado passa intacto.
- **Entrada:** ação registrada sem skill; ação e skill registradas.
- **Esperado:** a mesma próxima ação e nenhum aviso.

### 3. `test_missing_registry_skips_its_check` (3 casos)
- **Valida:** sem um registro, o que ele verificaria não é verificado.
- **Entrada:** ação e skill desconhecidas sem nenhum registro; skill desconhecida só com o registro de ações; ação desconhecida só com o de skills.
- **Esperado:** a mesma próxima ação e nenhum aviso.

### 4. `test_unregistered_item_drops_next_action_with_warning` (2 casos)
- **Valida:** um item não registrado tira a sugestão e gera um aviso só.
- **Entrada:** ação desconhecida com skill registrada; ação registrada com skill desconhecida.
- **Esperado:** próxima ação vazia e o aviso esperado, da ação ou da skill.

### 5. `test_unregistered_action_and_skill_warn_in_order`
- **Valida:** os dois erros aparecem juntos.
- **Entrada:** ação e skill desconhecidas.
- **Esperado:** próxima ação vazia e dois avisos, primeiro o da ação e depois o da skill.

### 6. `test_external_action_is_not_looked_up`
- **Valida:** ação externa, que é de humano, não é procurada no registro.
- **Entrada:** `git commit`, externa, com os dois registros configurados.
- **Esperado:** a mesma próxima ação e nenhum aviso.

## Caso de uso (`BaseUseCase.run`)
Camada: unitário de `application/base/use_case/`. Doubles: o logger falso e os comandos que gravam eventos, que já existem no arquivo.

### 7. `test_unregistered_next_action_on_success_keeps_result_and_commands`
- **Valida:** no sucesso, a sugestão errada não derruba a execução (defeito 3).
- **Entrada:** caso de uso que roda um comando reversível e sugere uma ação desconhecida.
- **Esperado:** status `ok`, dados presentes, erro e próxima ação vazios, o aviso esperado, e o comando executado sem ser desfeito.

### 8. `test_next_action_warning_does_not_leak_into_next_run`
- **Valida:** o aviso é só da execução que o gerou.
- **Entrada:** a mesma instância chamada duas vezes: primeiro sugere uma ação desconhecida, depois uma registrada.
- **Esperado:** a primeira resposta traz o aviso; a segunda, nenhum aviso e a próxima ação.

### 9. `test_unregistered_next_action_on_error_keeps_original_error`
- **Valida:** no erro, a sugestão errada não apaga o erro original (defeito 2).
- **Entrada:** caso de uso que roda um comando irreversível e levanta `BlockedActionError` com uma skill desconhecida na próxima ação.
- **Esperado:** status `blocked`, código e mensagem originais, próxima ação vazia e dois avisos: o de rollback e depois o aviso esperado.

### 10. `test_registered_next_action_on_error_is_kept` (já passa)
- **Valida:** a sugestão certa de um erro chega à resposta.
- **Entrada:** `BlockedActionError` com ação e skill registradas.
- **Esperado:** status `blocked`, a mesma próxima ação e nenhum aviso.
- **Quebra:** fazer o `UseCaseErrorHandler` devolver a próxima ação sempre vazia.

---

## Testes antigos que mudam
Os da seção 4 da `TASK.md`:

| Teste | Vira |
|---|---|
| `test_next_action_validation_failure_on_success_triggers_rollback_and_returns_blocked` | Testes 7 e 8; os casos de ação e de skill ficam no 4 |
| `test_next_action_validation_runs_on_application_error_next_action` | Testes 9 e 10 |
| `test_next_action_validator_accepts_none_unconfigured_registries_and_valid_next_action` | Testes 1, 2 e 3 |
| Os dois `test_action_registry_validates_..._next_actions_...` | Saem sem substituto: `NextAction` já testa a regra |
| `test_skill_registry_registers_queries_lists_and_validates_skills` | `test_skill_registry_registers_queries_and_lists_skills`, sem `validate_skill` |
| `test_skill_registry_rejects_duplicate_registration_and_unknown_skills` | O mesmo, sem `validate_skill` |
| Os dois testes de fachada | Os mesmos, sem os dois protocolos |

Os dois testes de skill e o de `test_container.py`, que só perdem linhas, continuam passando na fase Red. `_FakeActionRegistry` e os imports que só esses testes usavam saem junto.

## O que já está coberto e não se repete
- **Próxima ação registrada no sucesso, pelo caso de uso:** `test_container.py`, com ação e skill nos registros reais.
- **Ação externa exige humano:** `test_result_models.py`.
- **Avisos no envelope e no texto:** `test_formatters.py`.
- **Nomes que saem do código:** o `grep` dos critérios da `TASK.md`.
