---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on:
  - 00_02_01_migracao_numeracao_specs
  - 00_02_02_padrao_arquitetural_universal
  - 00_02_03_convencoes_codigo_universais
allowed_wiring_files:
  - docs/references/testing.md
allowed_existing_files: []
fast_track: false
---

# Task 04: Padrão Universal de Testes e Especialização Local (`testing_standard.md` + `guidelines/project/testing.md`)

## 1. Objetivo
Dividir `docs/references/testing.md` em dois documentos com fronteira clara (Seção 4.5 da `SPEC.md`):
1. Criar **`guidelines/py_sdd_toolkit/testing_standard.md`**: padrão universal de testes e TDD 100% agnóstico de domínio (testes atômicos, anti-bloat real sem "alvo ~5", alerta em ~15 testes, espelhamento da nova topologia, isolamento por camada, stubs mínimos com `# sdd-task:` no topo e trava SHA-256 `test_files`).
2. Criar **`guidelines/project/testing.md`**: especialização enxuta e local do repositório `py-sdd-toolkit`, **referenciando e estendendo obrigatoriamente** `../py_sdd_toolkit/testing_standard.md` sem duplicar regras universais.

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` e branch `00_proj_bootstrap`).
- `00_02_02_padrao_arquitetural_universal` (nova topologia `application/`/`domain/`/`integrations/`/`utils/` e `protocols.py`).
- `00_02_03_convencoes_codigo_universais` (nova convenção `# sdd-task:` empilhado no topo do arquivo).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/testing.md:1-64` — guia atual misturando padrão universal de TDD/espelhamento/hashes com contratos locais do `py-sdd-toolkit` (`:1-3,:9-24,:33-34,:42-44,:49-50,:56,:58`).

## 4. Escopo de Criação/Alteração da Task

```text
guidelines/
├── py_sdd_toolkit/
│   └── testing_standard.md  # [C] Padrão universal de testes e TDD (agnóstico de
│                            #     domínio, exportável para projetos usuários)
└── project/
    └── testing.md           # [C] Especialização local do py-sdd-toolkit (estende
                             #     ../py_sdd_toolkit/testing_standard.md)
```

Após a criação dos dois documentos acima, remover `docs/references/testing.md`. `guidelines/py_sdd_toolkit/testing_standard.md` não pode conter comandos hardcoded (`uv run pytest`), contratos ACI ou nomes de exceções locais do toolkit.

## 5. Contratos e Snippets de Referência

### Estrutura Obrigatória de `guidelines/py_sdd_toolkit/testing_standard.md`
1. **Regra de Adoção e Extensão:** explicita que, quando o projeto criar `guidelines/project/testing.md`, ele **deve obrigatoriamente referenciar e estender** `guidelines/py_sdd_toolkit/testing_standard.md` sem conflitar com atomicidade e isolamento.
2. **Estrutura Espelhada (`tests/`):** `tests/<interface>/`, `tests/application/`, `tests/domain/`, `tests/integrations/`, `tests/utils/` (arquivos `test_<modulo_ou_operacao>.py`).
3. **Testes Atômicos e Política Anti-Bloat:**
   - **1 comportamento / 1 `assert` por teste** como regra padrão (múltiplos `assert` permitidos apenas quando estritamente ligados à verificação do mesmo estado/contrato resultante ou comparação direta do DTO esperado).
   - Remoção definitiva da meta "alvo ~5 testes".
   - Proibição de testes de baixo valor (getters triviais, validações nativas de Pydantic/dataclass sem regra customizada, testes diretos de métodos privados `_helper`).
   - Incentivo a `@pytest.mark.parametrize` para variações de entrada do mesmo comportamento.
   - **Alerta de escopo em ~15 testes atômicos:** serve exclusivamente como sinal para revisar se a task está grande demais (ou pedir liberação explícita), **nunca** para fundir comportamentos distintos no mesmo teste.
4. **Isolamento por Camada:** `domain/` com doubles de `protocols.py` (sem I/O real), `application/` com `SharedContext`/doubles, `integrations/` em diretórios isolados (`tmp_path`) ou transporte mockado, `utils/` puro ou `tmp_path`.
5. **Ciclo TDD (Red → Green) e Trava SHA-256:** referencia `SDD_TEST_CMD` e `SDD_CHECK_CMD` do `AGENTS.md` (sem comando hardcoded), plano declarativo `TESTS.md` sem código, stubs mínimos (`NotImplementedError` + `# sdd-task:` no topo do arquivo) e frontmatter uniforme `test_files` com `sha256sum`.

### Escopo Enxuto de `guidelines/project/testing.md`
```markdown
# Convenções de Testes do Projeto: py-sdd-toolkit

Este documento especializa as convenções de testes deste repositório, **adotando e estendendo obrigatoriamente** [../py_sdd_toolkit/testing_standard.md](../py_sdd_toolkit/testing_standard.md).
```
Contém exclusivamente especializações locais:
- Sandboxes Git isolados em `tmp_path` (`git init` em diretório temporário, nunca no repositório real).
- Testes de contrato da borda CLI dual e `application/`: envelope JSON ACI de 10 chaves, `schema_version`, mapeamento `ResultStatus -> exit_code` (`OK=0`, `BLOCKED=1`, `CORRUPTED=2`, `ERROR=3`), `BlockedActionError`, `CorruptedStateError` e `InternalApplicationError`.
- Execução determinística via `SDD_TEST_CMD` e `SDD_CHECK_CMD` declarados no `AGENTS.md`.

## 6. Critérios Objetivos de Conclusão
1. `guidelines/py_sdd_toolkit/testing_standard.md` e `guidelines/project/testing.md` existem e `docs/references/testing.md` foi removido.
2. `testing_standard.md` é 100% agnóstico de domínio (zero menções a `uv run`, `py-sdd-toolkit`, `BlockedActionError`, ACI, `services/domain/`, `ports.py` ou "alvo ~5 testes") e documenta atomicidade (1 comportamento / 1 `assert`), `@pytest.mark.parametrize`, alerta em ~15 testes, `# sdd-task:` no topo e a regra de extensão obrigatória para `guidelines/project/testing.md`.
3. `guidelines/project/testing.md` referencia e estende explicitamente `../py_sdd_toolkit/testing_standard.md` (link relativo válido) e mantém apenas as especializações locais do `py-sdd-toolkit`.
4. Zero alterações em `src/`, `tests/` e `pyproject.toml`; `SDD_TEST_CMD` e `SDD_CHECK_CMD` permanecem 100% verdes.
