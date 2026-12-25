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
  - 00_02_04_padrao_testes_e_especializacao_local
allowed_wiring_files:
  - docs/references/architecture.md
  - AGENTS.md
  - .agents/skills/toolkit-create-command/SKILL.md
  - .agents/skills/sdd-notes-reference/SKILL.md
allowed_existing_files: []
fast_track: false
---

# Task 05: Arquitetura Alvo do Projeto, `AGENTS.md` e Skills Internas (`toolkit-create-command` + `bootstrap-notes-reference`)

## 1. Objetivo
Consolidar todos os ativos **específicos deste repositório** e concluir a remoção de `docs/` (Seções 3, 4.7 e 4.8 da `SPEC.md`):
1. Migrar e calibrar `docs/references/architecture.md` → **`guidelines/project/architecture.md`** descrevendo a arquitetura-alvo calibrada do `py-sdd-toolkit` em total conformidade com `../py_sdd_toolkit/architecture_standard/README.md`, removendo em seguida `docs/references/` e `docs/` vazio.
2. Atualizar **`AGENTS.md`** (preservando o symlink `CLAUDE.md -> AGENTS.md`).
3. Renomear **`.agents/skills/sdd-notes-reference/` → `.agents/skills/bootstrap-notes-reference/`** (preservando `references/` intactas e o symlink `.claude/skills -> ../.agents/skills`).
4. Calibrar **`.agents/skills/toolkit-create-command/SKILL.md`** em coerência integral com `guidelines/project/architecture.md` e o novo contrato de `sdd-create-use-case`.

## 2. Dependências Prévias
- `00_02_01_migracao_numeracao_specs` (árvore `specs/00_proj_bootstrap/` e branch `00_proj_bootstrap`).
- `00_02_02_padrao_arquitetural_universal`, `00_02_03_convencoes_codigo_universais`, `00_02_04_padrao_testes_e_especializacao_local` (todos os documentos em `guidelines/py_sdd_toolkit/` e `guidelines/project/testing.md` já criados para que `docs/` possa ser removido sem órfãos).

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `docs/references/architecture.md:1-71` — especialização local atual do `py-sdd-toolkit`.
- `AGENTS.md:16,21-30` (espelhado via symlink `CLAUDE.md -> AGENTS.md`) — seção 2 (estrutura de `specs/` e branch) e seção 3 (tabela de referências).
- `.agents/skills/toolkit-create-command/SKILL.md:1-92` — skill interna acoplada a `app/`, `services/`, `BaseContainer`, `BaseOrchestrator`, `StateValidatorPort`, `docs/references/`.
- `.agents/skills/sdd-notes-reference/SKILL.md:2,12,16` — metadados `name:`, título e caminho da pasta temporária de notas.

## 4. Escopo de Criação/Alteração da Task

```text
AGENTS.md                                        # [A] Atualiza estrutura specs/<EE>_*, branch
                                                 #     <EE>_<epico>, tabela guidelines/ e
                                                 #     bootstrap-notes-reference (CLAUDE.md intacto)
guidelines/
└── project/
    └── architecture.md                          # [C] Especialização alvo calibrada do
                                                 #     py-sdd-toolkit (estende ../py_sdd_toolkit/)
.agents/
└── skills/
    ├── bootstrap-notes-reference/               # [A] Renomeada de sdd-notes-reference/
    │   └── SKILL.md                             # [A] Atualiza name, título e caminho (:2,:12,:16);
    │                                            #     references/ (20 notas) permanece intacto
    └── toolkit-create-command/
        └── SKILL.md                             # [A] Alinha para guidelines/, application/,
                                                 #     BaseComposer/BaseUseCase stateless,
                                                 #     StateValidatorProtocol e use_case_factory
```

Remover `docs/references/architecture.md`, `docs/references/` e o diretório `docs/` vazio. Usar movimentação de filesystem (`mv`, nunca `git mv`) para renomear `.agents/skills/sdd-notes-reference/` → `.agents/skills/bootstrap-notes-reference/`. Os symlinks `CLAUDE.md -> AGENTS.md` e `.claude/skills -> ../.agents/skills` devem permanecer symlinks válidos.

## 5. Contratos e Snippets de Referência

### `guidelines/project/architecture.md` (Arquitetura-Alvo do `py-sdd-toolkit`)
- Cabeçalho **referenciando e estendendo obrigatoriamente** `../py_sdd_toolkit/architecture_standard/README.md` e `../py_sdd_toolkit/code_conventions/README.md`.
- **Seção 1 (`cli/` + `main.py`):** preserva todos os contratos ACI (`schema_version`, envelope JSON de 10 chaves, `ResultStatus -> exit_code`, `stdout` puro vs. `stderr`), explicita `main.py` sem imports de `application/` e `cli/` importando apenas `application/`, `utils/` e stdlib (nunca `domain/` ou `integrations/`), removendo menção a `streams/` com Null Objects artificiais.
- **Seção 2 (`application/` substituindo `app/`):**
  - `application/context.py` + `application/bootstrap.py` (`AppConfig`, `SharedContext`, `SharedContextFactory`);
  - `application/error_handling/` (`ErrorCode` 16 códigos, `ErrorViolation`, `ExecutionError`, `ApplicationError` -> `BlockedActionError`, `CorruptedStateError`, `InternalApplicationError`);
  - `application/results/` (`ResultStatus`, `WarningItem`, `ActionActor`, `NextAction`, `ResultProtocol`, `ExecutionResult`, `ExecutionResultFactory`);
  - `application/state/` (`AbstractState`, `AbstractSpecState`, `AbstractTaskState`, `NeutralState`, `WorkflowContext`, `StateSnapshot`, **`StateValidatorProtocol`**);
  - `application/commands/` (`BaseCommand`, `ReversibleCommand`, `IrreversibleCommand`);
  - `application/base/` (**`BaseComposer`** montando diretamente `BaseUseCase` em `build()`, e **`BaseUseCase`** *stateless* entre execuções com `run()`/`__call__()` `@final`, pilha LIFO local por execução, `rollback()` idempotente, validação de `NextAction` e tradução centralizada de erros — **sem `BaseContainer` nem `BaseOrchestrator`**);
  - `application/registry/` (`actions/` com `ActionDescriptor.use_case_factory` e `skills/`) e `application/use_cases/<caso_de_uso>/` (`__init__.py`, `dtos.py`, `composer.py`, `use_case.py`).
- **Seção 3 (`domain/`, `integrations/`, `utils/` e `resources/`):** nova topologia na raiz de `src/py_sdd_toolkit/` (eliminando `services/`).
- **Seção 4 (`allowed_wiring_files`):** restrito a `application/context.py`, `application/bootstrap.py`, `application/registry/`, `cli/router/`, `cli/runner/` e `cli/parser/` (sem listar `__init__.py` de pacotes agrupadores).

### `AGENTS.md` (Seções 2 e 3)
```markdown
## 2. Fluxo SDD e Guardrails

- Todo desenvolvimento segue `specs/<EE>_<epico>/<EE>_<SS>_<spec>/` (tasks em `tasks/<EE>_<SS>_<TT>_<task>/`), orquestrado pela skill `sdd-workflow`, com 1 etapa ou task por sessão (`/clear` entre etapas).
- **1 branch por épico:** trabalhe sempre na branch `<EE>_<epico>` (nunca `main`/`master`).

## 3. Referências Sob Demanda (`guidelines/`)

| Documento | Quando Consultar |
|---|---|
| [guidelines/project/architecture.md](guidelines/project/architecture.md) | Arquitetura do projeto, camadas, fronteiras de dependência (`application/`, `domain/`, `integrations/`, `utils/`) e `allowed_wiring_files` (estende `guidelines/py_sdd_toolkit/architecture_standard/README.md`). |
| [guidelines/py_sdd_toolkit/code_conventions/README.md](guidelines/py_sdd_toolkit/code_conventions/README.md) | Granularidade, classes, funções, DTOs, modelos, protocolos, exceções, config e isolamento por task (`# sdd-task:`). |
| [guidelines/py_sdd_toolkit/testing_standard.md](guidelines/py_sdd_toolkit/testing_standard.md) | Padrão universal de testes atômicos, TDD, stubs e trava SHA-256. |
| [guidelines/project/testing.md](guidelines/project/testing.md) | Especialização local de testes (sandboxes Git, contratos ACI e exit codes; estende `testing_standard.md`). |
| Skill `bootstrap-notes-reference` *(temporária)* | Consultar sob demanda (1 a 3 notas por vez) para validar contratos específicos de `F01`–`F25`, máquina de estados, contrato JSON ACI e DAG de ondas durante a construção do toolkit. |
```

## 6. Critérios Objetivos de Conclusão
1. `guidelines/project/architecture.md` existe, referencia e estende `../py_sdd_toolkit/architecture_standard/README.md` e `../py_sdd_toolkit/code_conventions/README.md` sem conflito, refletindo 100% da Seção 4.8 da `SPEC.md`; `docs/` não existe mais.
2. `AGENTS.md` está atualizado com a nova estrutura hierárquica, tabela `guidelines/` (incluindo `testing_standard.md`) e `bootstrap-notes-reference`, mantendo `CLAUDE.md -> AGENTS.md` como symlink válido.
3. `.agents/skills/sdd-notes-reference/` não existe mais; `.agents/skills/bootstrap-notes-reference/SKILL.md` está atualizado nas linhas 2, 12 e 16, as 20 notas em `references/` permanecem inalteradas e `.claude/skills -> ../.agents/skills` segue como symlink válido.
4. `.agents/skills/toolkit-create-command/SKILL.md` está 100% alinhada a `guidelines/project/architecture.md`, `guidelines/project/testing.md`, `guidelines/py_sdd_toolkit/testing_standard.md`, `application/`, `domain/`/`integrations/`, `dtos.py`/`composer.py`/`use_case.py`, `BaseComposer`/`BaseUseCase` *stateless*, `StateValidatorProtocol`, `use_case_factory` e `tests/application/` (zero ocorrências de `docs/references/`, `BaseContainer`, `BaseOrchestrator`, `orchestrator.py`, `container.py`, `StateValidatorPort`, `services/`).
5. Zero alterações em `src/`, `tests/` e `pyproject.toml`; `SDD_TEST_CMD` e `SDD_CHECK_CMD` permanecem 100% verdes.
