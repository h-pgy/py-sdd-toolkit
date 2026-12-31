---
status: locked
---

# Plano de Testes — Task 11: Recusa de chave desconhecida

- **Arquivos:** `tests/application/registry/actions/test_action_registry.py` (3 testes novos) e `tests/test_main.py` (2 novos).
- **Total:** 5 testes novos, 8 casos com a parametrização. Nenhum teste antigo muda.
- **Fase Red:** os 8 casos falham, porque hoje a chave desconhecida é ignorada.
- **Doubles:** nenhum novo. O validador roda com modelos de teste; de ponta a ponta, a fixture `run_cli` com a ação `demo`, como está.
- **Código em `src/` nesta etapa:** só o marcador `# sdd-task:` em `input_validator.py`. Não há assinatura nova, então não há stub. `pyproject.toml`, `uv.lock` e `architecture.md` ficam para a implementação.

---

## Validador (`ActionInputValidator`)
Camada: unitário de `application/registry/actions/`.

### 1. `test_action_input_validator_blocks_unknown_key` (3 casos: primeiro nível, objeto interno e item de lista)
- **Valida:** chave que a entrada não tem é recusada em qualquer nível, e `target` é o caminho dela.
- **Entrada:** dados válidos com uma chave a mais: `nome`, `target.x` e `targets.0.x`. A lista usa um modelo de teste novo.
- **Esperado:** `BlockedActionError` com código `INVALID_ARGUMENT` e uma violação só, com `rule` igual a `extra_forbidden` e `target` igual ao caminho.

### 2. `test_action_input_validator_blocks_unknown_key_even_if_model_accepts_it` (2 casos: `allow` e `ignore`)
- **Valida:** a regra vence o que o modelo declarar em `extra`. Sem isso, uma ação poderia desligar a recusa.
- **Entrada:** modelo de teste com `extra` declarado, e uma chave a mais.
- **Esperado:** `BlockedActionError`, com `target` igual ao nome da chave.

### 3. `test_action_input_validator_reports_unknown_key_and_invalid_value_together`
- **Valida:** a chave desconhecida não esconde os outros erros, nem o contrário.
- **Entrada:** `name` com número no lugar de texto e a chave `nome`.
- **Esperado:** as violações são exatamente as de `name` e `nome`.

## CLI de ponta a ponta
Camada: contrato da borda, pela `main_agent`, com a ação `demo`.

### 4. `test_agent_blocks_unknown_input_key`
- **Valida:** o que chega a quem chamou, e que a ação não roda.
- **Entrada:** `sdd_agent demo --input '{"nome": "ana"}'`.
- **Esperado:** saída `1`, `stderr` vazio e o envelope completo de bloqueio: `data` nulo, código `INVALID_ARGUMENT` e, em `violations`, o item mostrado na seção 4 da `TASK.md`.

### 5. `test_agent_blocks_envelope_received_by_pipe`
- **Valida:** a resposta de uma ação, ligada por pipe na seguinte, é recusada, em vez de rodar com os valores padrão.
- **Entrada:** `sdd_agent demo`, com a saída real de outro `sdd_agent demo` no pipe.
- **Esperado:** saída `1`, `stderr` vazio, `data` nulo, código `INVALID_ARGUMENT` e as 10 chaves do envelope como `target` em `violations`.

---

## O que já está coberto e não se repete
- **A resposta de `schema` não muda:** `test_agent_schema_forms_return_same_response`, que compara o schema inteiro, e `test_agent_schema_request_answers_without_reading_stdin_or_building_use_case`.
- **Entrada válida e entrada vazia continuam rodando:** `test_action_input_validator_accepts_valid_json_string_and_mapping_payloads` e `test_agent_input_follows_precedence`.
- **Mínimo do Pydantic e `architecture.md`:** critérios da `TASK.md`, conferidos por `git diff` na implementação.
