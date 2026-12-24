---
approved: false
implemented: false
task_type: docs
requires_tests: false
spec_version: 1
depends_on: []
allowed_wiring_files:
  - specs/proj_bootstrap/01_contratos_cli/IDEACAO.md
  - specs/proj_bootstrap/01_contratos_cli/CODIGO_RELACIONADO.md
  - specs/proj_bootstrap/01_contratos_cli/SPEC.md
  - specs/proj_bootstrap/01_contratos_cli/REVIEW.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/01_gestao_de_erros/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/02_skill_registry/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/03_modelos_e_contexto_estado/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/04_estados_abstratos_e_validador/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/05_modelos_resultado/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/06_protocolo_e_execution_result/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/07_comandos_atomicos/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/08_ciclo_de_vida_app/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/09_action_registry/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/10_contexto_e_container/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/11_cli_models_e_formatter/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/12_cli_router/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/13_main_composition_root/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/14_alinhamento_documentacao/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/15_skills_use_case_e_comandos/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/16_bugfix_use_case_lifecycle/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/17_bugfix_cli_emissao_e_quoting/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/18_refactor_arquitetura_e_simplicidade/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/19_docs_referencia_testes/TASK.md
  - specs/proj_bootstrap/01_contratos_cli/tasks/20_reorganizacao_espelhamento_testes/TASK.md
  - specs/proj_bootstrap/02_calibracao_arquitetura_padrao/IDEACAO.md
  - specs/proj_bootstrap/02_calibracao_arquitetura_padrao/CODIGO_RELACIONADO.md
  - specs/proj_bootstrap/02_calibracao_arquitetura_padrao/SPEC.md
  - specs/proj_bootstrap/03_init_projeto/IDEACAO.md
  - specs/proj_bootstrap/03_init_projeto/CODIGO_RELACIONADO.md
  - specs/proj_bootstrap/03_init_projeto/SPEC.md
  - specs/proj_bootstrap/04_autodocumentacao_readme_dominio/IDEACAO.md
  - specs/proj_bootstrap/04_autodocumentacao_readme_dominio/CODIGO_RELACIONADO.md
  - specs/proj_bootstrap/04_autodocumentacao_readme_dominio/SPEC.md
allowed_existing_files: []
fast_track: false
---

# Task 01: Migração Retroativa da Numeração Hierárquica em `specs/` (`00_proj_bootstrap`)

## 1. Objetivo
Executar a **Task 01 bloqueante** definida na Seção 4.6 da `SPEC.md`: migrar retroativamente toda a árvore `specs/proj_bootstrap/` para o padrão hierárquico `<EE>_<epico>/<EE>_<SS>_<spec>/tasks/<EE>_<SS>_<TT>_<task>/` usando o prefixo de épico `00`, atualizando caminhos internos e `depends_on` nos artefatos `.md` sem alterar hashes SHA-256 em `TESTS.md`, flags de status ou qualquer arquivo de código.

> [!IMPORTANT]
> **Checkpoint Humano Obrigatório ao Final desta Task:**
> Ao concluir esta task, o fluxo **pausa obrigatoriamente** antes da Task 02 para que o usuário humano execute:
> ```bash
> git branch -m proj_bootstrap 00_proj_bootstrap
> ```
> A IA **nunca** executa comandos Git de escrita. Somente após a branch estar renomeada para `00_proj_bootstrap` o gate `git branch --show-current == <epico>` volta a ficar verde para as tasks `00_02_02_*` em diante.

## 2. Dependências Prévias
- Nenhuma (`depends_on: []`). Todas as demais tasks desta spec (`00_02_02_*` a `00_02_07_*`) dependem diretamente desta task.

## 3. Código Existente Relacionado (Reuso Obrigatório)
Referência completa em [../../CODIGO_RELACIONADO.md](../../CODIGO_RELACIONADO.md):
- `specs/proj_bootstrap/` — diretório atual do épico contendo `01_contratos_cli/` (20 pastas `01_*`..`20_*`), `02_calibracao_arquitetura_padrao/` (com tasks `00_02_01_*`..`00_02_07_*`), `03_init_projeto/` e `04_autodocumentacao_readme_dominio/`.
- `specs/proj_bootstrap/01_contratos_cli/SPEC.md` — painel `<!-- SDD-TASKS-START -->` e referências internas às 20 tasks.
- `specs/proj_bootstrap/*/CODIGO_RELACIONADO.md:2` — campo `spec:` no frontmatter YAML das 4 specs.
- `specs/proj_bootstrap/*/IDEACAO.md:10-11` — cabeçalhos de épico e caminho da spec.
- `specs/proj_bootstrap/01_contratos_cli/REVIEW.md:7` — título e referências internas.
- `specs/proj_bootstrap/03_init_projeto/SPEC.md:53` — link absoluto apontando para `specs/proj_bootstrap/03_init_projeto/CODIGO_RELACIONADO.md`.
- `specs/proj_bootstrap/04_autodocumentacao_readme_dominio/SPEC.md:117` — exemplo de caminho de `# sdd-task:` citando `specs/proj_bootstrap/04_autodocumentacao_readme_dominio/`.

## 4. Escopo de Criação/Alteração da Task

```text
specs/
└── 00_proj_bootstrap/                               # [A] Renomeada de specs/proj_bootstrap/
    ├── 00_01_contratos_cli/                         # [A] Renomeada de 01_contratos_cli/
    │   ├── IDEACAO.md                               # [A] Atualiza épico/caminho da spec
    │   ├── CODIGO_RELACIONADO.md                    # [A] Atualiza frontmatter spec: e caminhos
    │   ├── SPEC.md                                  # [A] Atualiza Painel de Tasks e caminhos internos
    │   ├── REVIEW.md                                # [A] Atualiza título/caminhos para 00_01_*
    │   └── tasks/
    │       └── 00_01_01_* .. 00_01_20_*/            # [A] Renomeadas de 01_*..20_*; atualiza depends_on
    │           └── TASK.md                          #     e caminhos internos (TESTS.md intactos)
    ├── 00_02_calibracao_arquitetura_padrao/         # [A] Renomeada de 02_calibracao_arquitetura_padrao/
    │   ├── IDEACAO.md                               # [A] Atualiza cabeçalho épico/caminho da spec
    │   ├── CODIGO_RELACIONADO.md                    # [A] Atualiza frontmatter spec: e caminhos
    │   ├── SPEC.md                                  # [A] Sincroniza Painel de Tasks ao concluir Task 01
    │   └── tasks/
    │       └── 00_02_01_* .. 00_02_07_*/            #     Pastas já criadas no padrão 00_02_<TT>_*
    ├── 00_03_init_projeto/                          # [A] Renomeada de 03_init_projeto/ (preserva needs_review: true)
    │   ├── IDEACAO.md                               # [A] Atualiza épico/caminho
    │   ├── CODIGO_RELACIONADO.md                    # [A] Atualiza frontmatter spec:
    │   └── SPEC.md                                  # [A] Atualiza link absoluto da linha 53 e caminhos
    └── 00_04_autodocumentacao_readme_dominio/       # [A] Renomeada de 04_autodocumentacao_readme_dominio/
        ├── IDEACAO.md                               # [A] Atualiza épico/caminho (preserva needs_review: true)
        ├── CODIGO_RELACIONADO.md                    # [A] Atualiza frontmatter spec:
        └── SPEC.md                                  # [A] Atualiza referência na linha 117
```

A movimentação de pastas deve ser feita por comandos de filesystem (`mv`), **nunca** via `git mv` ou qualquer comando Git de escrita. Nenhum arquivo `TESTS.md` tem seus hashes `test_files` alterados; nenhum arquivo em `src/`, `tests/` ou `pyproject.toml` é tocado (incluindo os comentários `# sdd-task:` legados em `src/`).

## 5. Contratos e Snippets de Referência

### Mapa de Renomeação Canônica
```text
specs/proj_bootstrap/                                     -> specs/00_proj_bootstrap/
  01_contratos_cli/                                       -> 00_01_contratos_cli/
    tasks/<TT>_<nome>/  (01..20)                          -> tasks/00_01_<TT>_<nome>/
  02_calibracao_arquitetura_padrao/                       -> 00_02_calibracao_arquitetura_padrao/
    tasks/00_02_<TT>_<nome>/  (01..07)                    -> (mantém nome 00_02_<TT>_<nome>/)
  03_init_projeto/                                        -> 00_03_init_projeto/
  04_autodocumentacao_readme_dominio/                     -> 00_04_autodocumentacao_readme_dominio/
```

### Exemplo de Atualização de Frontmatter e Referências
```yaml
# CODIGO_RELACIONADO.md (nas 4 specs)
spec: 00_proj_bootstrap/00_01_contratos_cli

# TASK.md em 00_01_contratos_cli/tasks/00_01_<TT>_*/TASK.md
depends_on:
  - 00_01_01_gestao_de_erros
```

```markdown
<!-- 00_03_init_projeto/SPEC.md:53 -->
Levantamento completo registrado em [CODIGO_RELACIONADO.md](CODIGO_RELACIONADO.md).
```

*(Observação: manter preservado o texto histórico da `00_02_calibracao_arquitetura_padrao/SPEC.md` onde `specs/proj_bootstrap/` aparece como descrição da migração de origem → destino.)*

## 6. Critérios Objetivos de Conclusão
1. `specs/proj_bootstrap/` não existe mais; `specs/00_proj_bootstrap/` contém exatamente `00_01_contratos_cli/` (com as 20 pastas `00_01_01_*`..`00_01_20_*`), `00_02_calibracao_arquitetura_padrao/` (com `00_02_01_*`..`00_02_07_*`), `00_03_init_projeto/` e `00_04_autodocumentacao_readme_dominio/`.
2. O frontmatter `spec:` dos 4 `CODIGO_RELACIONADO.md`, os cabeçalhos de `IDEACAO.md`, o Painel de Tasks de `00_01_contratos_cli/SPEC.md`, `00_01_contratos_cli/REVIEW.md`, os `depends_on`/caminhos internos das 20 `TASK.md` da spec `00_01` e as referências de caminho em `00_03_init_projeto/SPEC.md:53` e `00_04_autodocumentacao_readme_dominio/SPEC.md:117` refletem os novos nomes hierárquicos.
3. Todos os hashes SHA-256 em `test_files` dos 15 `TESTS.md` de `00_01_contratos_cli` permanecem intactos, assim como todas as flags `approved`/`implemented`/`needs_review` pré-existentes (`00_03` e `00_04` continuam `needs_review: true`; `00_01` continua `implemented: true`).
4. Nenhum arquivo em `src/`, `tests/` ou `pyproject.toml` foi alterado (`git diff -- src tests pyproject.toml` vazio) e `SDD_TEST_CMD` + `SDD_CHECK_CMD` permanecem 100% verdes.
5. `00_02_01_migracao_numeracao_specs/TASK.md` marcada como `implemented: true`, Painel de Tasks de `00_02_calibracao_arquitetura_padrao/SPEC.md` sincronizado e usuário explicitamente instruído a executar `git branch -m proj_bootstrap 00_proj_bootstrap` antes de iniciar a Task 02.
