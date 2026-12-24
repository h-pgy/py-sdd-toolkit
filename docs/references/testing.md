# Convencoes de Testes e Sandboxes: py-sdd-toolkit

Este documento orienta as etapas `sdd-tdd`, `sdd-implementation` e `sdd-refactor` sobre organizacao, isolamento, politica anti-bloat e integridade da suite de testes do `py-sdd-toolkit`.

---

## 1. Estrutura Espelhada (`tests/`)

A arvore `tests/` espelha exatamente `src/py_sdd_toolkit/`:

```text
tests/
├── conftest.py
├── cli/
├── app/
└── services/
    ├── domain/
    │   ├── state_machine/
    │   ├── scaffold/
    │   ├── gate/
    │   ├── lifecycle/
    │   ├── status/
    │   ├── quality/
    │   └── doctor/
    ├── integrations/
    └── utils/
```

- Cada submodulo granular `services/domain/<grupo>/<operacao>/service.py` possui seu arquivo de teste correspondente em `tests/services/domain/<grupo>/test_<operacao>.py`.
- Arquivos de teste seguem o padrao `test_<modulo_ou_operacao>.py`.

---

## 2. Politica Anti-Bloat e Escopo por Task

- **Alvo:** ~5 testes de alto valor por task.
- **Teto padrao:** no maximo 15 testes por task.
- Priorize casos de teste coesos que validem comportamento observavel, contratos de DTO, fluxos principais e erros/invariantes criticos, evitando proliferacao de testes triviais de getters ou detalhes internos.
- Nunca crie testes inchados misturando varios cenarios distintos apenas para caber no teto; quando a task precisar de mais de 15 testes para manter cada caso focado, peca liberacao explicita ao usuario antes de ultrapassar o limite.

---

## 3. Isolamento, Doubles e Sandboxes

- **Testes de `services/domain/` (unitarios puros):**
  - Nunca tocam o filesystem real, Git real ou subprocessos.
  - Injetam fakes/stubs em memoria implementando as `typing.Protocol` definidas no `ports.py` local do submodulo.
- **Testes de `services/utils/`:**
  - Funcoes puras ou uso exclusivo de `tmp_path` (fixture padrao do `pytest`) quando houver leitura/escrita de arquivo.
- **Testes de `services/integrations/` (integracao controlada):**
  - Sempre operam em diretorios temporarios isolados via `tmp_path` (ex.: `git init` em `tmp_path` para testar o adapter Git, nunca o repositorio real do projeto).
- **Testes de `app/` e `cli/` (contrato):**
  - Validam orquestracao, `required_states`, mapeamento de excecoes (`BlockedActionError` -> exit code `1`, `CorruptedStateError` -> exit code `2`, `InternalApplicationError` -> exit code `3`) e o envelope JSON ACI de 10 chaves.

---

## 4. Ciclo TDD (Red -> Green) e Integridade de Hashes

1. **Pre-condicao (`sdd-tdd`):** rodar `SDD_TEST_CMD` (`uv run pytest -q --tb=short --no-header`) confirmando baseline 100% verde (ou exit code `5` de "nenhum teste coletado" apenas na primeira task greenfield).
2. **Plano declarativo (`TESTS.md`):** aprovado pelo usuario **sem blocos de codigo** antes de escrever testes ou stubs.
3. **Stubs minimos (Red limpo):** criar assinaturas com `# sdd-task:` lancando `NotImplementedError` para que os testes coletem e falhem apenas nas assercoes/stubs pendentes (nunca por `ImportError` ou `SyntaxError`).
4. **Trava SHA-256 (`test_files`):** ao finalizar `sdd-tdd`, registrar no frontmatter de `TESTS.md` a lista uniforme `test_files` (itens `- path` / `hash` com o `sha256sum` exato de cada arquivo de teste da task, mesmo quando houver apenas 1 arquivo).
   - Em `sdd-implementation`: proibido alterar testes sem autorizacao explicita do usuario para corrigir bug genuino no teste.
   - Em `sdd-refactor`: proibicao absoluta de alterar qualquer arquivo de teste.
