---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on:
  - 00_02_01_migracao_numeracao_specs
  - 00_02_05_arquitetura_projeto_agents_e_skills_internas
  - 00_02_06_skills_sdd_fluxo_e_planejamento
allowed_wiring_files:
  - .agents/skills/sdd-create-use-case/SKILL.md
  - .agents/skills/sdd-tdd/SKILL.md
  - .agents/skills/sdd-implementation/SKILL.md
  - .agents/skills/sdd-architecture-check/SKILL.md
  - .agents/skills/sdd-review/SKILL.md
  - .agents/skills/sdd-refactor/SKILL.md
allowed_existing_files: []
fast_track: false
---

# Task 07: Alinhamento das Skills SDD de Execução/Qualidade (6 skills) e Auditoria Final de Migração

## 1. Objetivo
Calibrar e desacoplar as 6 skills universais restantes do ciclo SDD (`sdd-create-use-case`, `sdd-tdd`, `sdd-implementation`, `sdd-architecture-check`, `sdd-review` e `sdd-refactor`) conforme a Seção 4.7 da `SPEC.md` e executar a **auditoria final de migração limpa** de toda a especificação (verificando zero referências legadas, integridade de symlinks e zero alterações em código).

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` e branch `00_proj_bootstrap`).
- `00_02_05_arquitetura_projeto_agents_e_skills_internas` (`guidelines/`, `AGENTS.md`, `bootstrap-notes-reference` e remoção de `docs/`).
- `00_02_06_skills_sdd_fluxo_e_planejamento` (primeiras 6 skills universais já alinhadas, permitindo a varredura final de 0 ocorrências residuais em todo o repositório ativo).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `.agents/skills/sdd-create-use-case/SKILL.md:5-64` — anatomia antiga `app/use_cases/`, `BaseContainer`/`BaseOrchestrator`, `models.py`/`container.py`/`orchestrator.py`, `services/`, `ports.py`.
- `.agents/skills/sdd-tdd/SKILL.md:4-49` — "alvo 5, máximo 15", "Agrupe asserções", `docs/references/` e `# sdd-task:` antigo.
- `.agents/skills/sdd-implementation/SKILL.md:4-36` — `docs/references/`, `sdd-notes-reference`, `ports` e `# sdd-task:` por `class`/`def`.
- `.agents/skills/sdd-architecture-check/SKILL.md:6-45` — `docs/references/architecture_standard/{checklist,app_layer,services_modules}.md`, "seções 1 a 6" e `BaseOrchestrator`.
- `.agents/skills/sdd-review/SKILL.md:4-40` — `docs/references/`, `<NN_nome_spec>` e consolidação de achados arquiteturais.
- `.agents/skills/sdd-refactor/SKILL.md:4-26` — `docs/references/`, "Fase 0" e termo `port`.

## 4. Escopo de Criação/Alteração da Task

```text
.agents/
└── skills/
    ├── sdd-create-use-case/SKILL.md    # [A] application/use_cases/ (dtos.py, composer.py,
    │                                   #     use_case.py), BaseComposer/BaseUseCase stateless,
    │                                   #     domain/integrations/protocols.py e guidelines/
    ├── sdd-tdd/SKILL.md                # [A] Testes atômicos (1 comportamento/1 assert),
    │                                   #     remove "alvo 5" e "Agrupe asserções", parametrize,
    │                                   #     alerta ~15, # sdd-task: no topo e testing_standard.md
    ├── sdd-implementation/SKILL.md     # [A] # sdd-task: empilhado no topo, <EE>_<SS>_<TT>,
    │                                   #     protocols, guidelines/, remove sdd-notes-reference
    ├── sdd-architecture-check/SKILL.md # [A] guidelines/, application_layer.md,
    │                                   #     modules_and_layers.md, BaseComposer/BaseUseCase e
    │                                   #     auditoria das Seções 1–7 (Anti-Overengineering)
    ├── sdd-review/SKILL.md             # [A] guidelines/, <EE>_<SS>_<nome_spec>, consolida
    │                                   #     achados Anti-Overengineering e redação neutra
    └── sdd-refactor/SKILL.md           # [A] guidelines/, termo protocol e redação neutra
```

Todas as 6 skills devem permanecer 100% focadas em regras universais e agnósticas de domínio, com redação neutra (sem "Fase 0 (Bootstrap sem CLI)" nem referência a `bootstrap-notes-reference`).

## 5. Contratos e Snippets de Referência

### Matriz de Ajustes por Skill
- **`sdd-create-use-case/SKILL.md`:** nova anatomia `application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`; sem `orchestrator.py`), `BaseComposer` (`build() -> BaseUseCase`) e `BaseUseCase` *stateless* entre chamadas, `domain/`/`integrations/`/`protocols.py`, referenciando `guidelines/py_sdd_toolkit/architecture_standard/application_layer.md` e `guidelines/project/architecture.md`.
- **`sdd-tdd/SKILL.md`:** testes atômicos (1 comportamento / 1 `assert` por teste), remove "alvo 5" e "Agrupe asserções", anti-bloat real + `@pytest.mark.parametrize`, alerta de escopo em ~15 testes atômicos (nunca fundindo comportamentos), stubs mínimos com `# sdd-task:` empilhado no topo do arquivo, escopo explícito, referenciando `guidelines/py_sdd_toolkit/testing_standard.md` (+ `guidelines/project/testing.md` quando existir), redação neutra.
- **`sdd-implementation/SKILL.md`:** `# sdd-task:` empilhado no cabeçalho do arquivo com caminho `specs/<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<nome_task>/TASK.md`, `protocols`, escopo explícito (`allowed_wiring_files`/`allowed_existing_files`), `guidelines/project/` e `guidelines/py_sdd_toolkit/`, redação neutra, remove `sdd-notes-reference`.
- **`sdd-architecture-check/SKILL.md`:** referencia `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/{checklist.md,application_layer.md,modules_and_layers.md}`, `BaseUseCase`/`BaseComposer`, e audita todas as **Seções 1–7** incluindo **Simplicidade e Anti-Overengineering** (e a regra de extensão obrigatória de `guidelines/project/architecture.md` / `testing.md`).
- **`sdd-review/SKILL.md`:** referencia `guidelines/project/architecture.md` e `guidelines/py_sdd_toolkit/architecture_standard/checklist.md`, formato `<EE>_<SS>_<nome_spec>`, consolida achados de **Anti-Overengineering** reportados por `sdd-architecture-check` na seção de Refatoração do `REVIEW.md`, redação neutra.
- **`sdd-refactor/SKILL.md`:** referencia `guidelines/project/` e `guidelines/py_sdd_toolkit/`, substitui `port` por `protocol`, redação neutra.

### Comandos de Auditoria Final de Migração (Somente Leitura)
```bash
# 1. Zero referências residuais nos ativos ativos (excluindo notas históricas em bootstrap-notes-reference/references/)
grep -rnE "docs/references/|docs/sdd_references/|app_layer\.md|services_modules\.md|sdd-notes-reference" \
  AGENTS.md guidelines/ .agents/skills/ --exclude-dir=references

# 2. Diretório docs/ removido e symlinks intactos
test ! -e docs && test -L CLAUDE.md && test -L .claude/skills

# 3. Zero alterações em código e testes
git diff --stat -- src/ tests/ pyproject.toml
```

## 6. Critérios Objetivos de Conclusão
1. Todas as 6 skills (`sdd-create-use-case`, `sdd-tdd`, `sdd-implementation`, `sdd-architecture-check`, `sdd-review`, `sdd-refactor`) refletem integralmente a Seção 4.7 da `SPEC.md` com redação neutra e agnóstica de domínio.
2. Verificação global de migração limpa retorna **0** ocorrências de `docs/references/`, `docs/sdd_references/`, `app_layer.md`, `services_modules.md` e `sdd-notes-reference` em `AGENTS.md`, `guidelines/` e `.agents/skills/` (excluindo `bootstrap-notes-reference/references/`).
3. `docs/` não existe; symlinks `CLAUDE.md -> AGENTS.md` e `.claude/skills -> ../.agents/skills` permanecem válidos e intactos.
4. `git diff -- src/ tests/ pyproject.toml` está estritamente vazio e `SDD_TEST_CMD` + `SDD_CHECK_CMD` permanecem 100% verdes.
