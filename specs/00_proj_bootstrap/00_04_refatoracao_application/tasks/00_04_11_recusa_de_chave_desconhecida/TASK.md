---
status: draft
task_type: task
spec_version: 4
depends_on:
  - 00_04_10_roteiro_unico_da_cli
allowed_existing_files:
  - guidelines/project/architecture.md
  - pyproject.toml
  - uv.lock
  - src/py_sdd_toolkit/application/registry/actions/input_validator.py
  - tests/test_main.py
  - tests/application/registry/actions/test_action_registry.py
---

# Task 11: Recusa de chave desconhecida

## 1. Objetivo
Chave que a entrada da ação não tem passa a responder `INVALID_ARGUMENT`, com o nome dela em `error.violations`. Hoje ela é ignorada, e a ação roda com os valores padrão.

A unidade é `application/registry/actions/`, no `ActionInputValidator`. Não é caso de uso nem borda, mas toda entrada de ação passa por ali, nos dois modos. Por isso a regra vale para qualquer ação, sem que ela declare nada.

## 2. Código relacionado
- `src/py_sdd_toolkit/application/registry/actions/input_validator.py:45`: `_validate_model()`, que já converte `ValidationError` em `BlockedActionError` com uma violação por erro.
- `tests/application/registry/actions/test_action_registry.py:291`: os testes de entrada inválida, com `_ComplexInput`, que tem objeto interno.
- `tests/conftest.py`: `run_cli` e a ação `demo`, usados como estão.

## 3. Arquivos
```text
guidelines/project/architecture.md   # [A] chave desconhecida entra na lista de entrada ruim, em "Comandos e entrada"
pyproject.toml                       # [A] pydantic>=2.0 vira pydantic>=2.12, o primeiro com extra em model_validate()
uv.lock                              # [A] só o mínimo do pydantic; a versão instalada não muda
src/py_sdd_toolkit/application/registry/actions/
└── input_validator.py               # [A] recusa chave desconhecida
tests/
├── test_main.py                     # [A] testes novos pela main_agent
└── application/registry/actions/
    └── test_action_registry.py      # [A] testes novos do validador
```

Nenhum teste existente muda. O mínimo do Pydantic foi autorizado pelo usuário em 30/12/2026 e não pede Python mais novo.

## 4. Snippets

**A recusa.** `extra="forbid"` vale para a entrada inteira, inclusive objetos e listas internos, e vence o que o modelo declarar. A chave desconhecida vira um erro do Pydantic como os outros, e a conversão que já existe monta a resposta.

```python
# src/py_sdd_toolkit/application/registry/actions/input_validator.py
def _validate_model(self, descriptor: ActionDescriptor[BaseModel], data: object) -> BaseModel:
    try:
        return descriptor.input_model.model_validate(data, extra="forbid")
    except ValidationError as exc:
        ...   # como hoje
```

**O que chega a quem chamou.** Com `{"nome": "ana"}`, em `error.violations`:

```json
[{"rule": "extra_forbidden", "target": "nome", "detail": "Extra inputs are not permitted"}]
```

Para detalhar: nada.

## 5. Critérios de conclusão
- [ ] Chave desconhecida no primeiro nível é recusada com `INVALID_ARGUMENT`, e `target` é o nome dela.
- [ ] Em objeto interno também, e `target` é o caminho (`target.x`).
- [ ] Chave desconhecida e valor inválido na mesma entrada aparecem os dois em `violations`.
- [ ] Pela `main_agent`, chave desconhecida responde com exit code `1`, `data` vazio e `stderr` vazio.
- [ ] Pela `main_agent`, o envelope de uma ação recebido por pipe é recusado.
- [ ] A resposta de `schema` não muda, e os testes da task 02 passam sem mudar asserção.
- [ ] `git diff` de `pyproject.toml` e `uv.lock` mostra só o mínimo do Pydantic.
- [ ] `SDD_TEST_CMD` e `SDD_CHECK_CMD` passam.

## 6. A conferir
- No `sdd`, a regra vale para o que o `parse_args` do binding devolve. Binding que devolver uma chave que a entrada não tem será bloqueado: é defeito do binding, e o teste da ação o mostra.
- `schema` não avisa que chave a mais é recusada. O agente descobre pelo erro, que traz o nome da chave.
