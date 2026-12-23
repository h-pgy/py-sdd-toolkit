---
name: sdd-workflow
description: >-
  Skill master orquestradora do fluxo de Spec-Driven Development (SDD) em modo
  Fase 0 (Bootstrap sem CLI). Acione ao iniciar, continuar, diagnosticar ou
  abrir fast-track de uma funcionalidade em specs/<epico>/<spec>/.
---

# Orquestrador SDD (sdd-workflow - Fase 0 Bootstrap)

## 1. Princípios Obrigatórios
- Modo Fase 0 (Bootstrap sem CLI): a CLI determinística `sdd` ainda não existe. Toda leitura de estado, criação de scaffolding, verificação de gates, diff consolidado e atualização de frontmatter YAML e tabela de tasks é feita diretamente sobre os arquivos em `specs/` e comandos nativos somente leitura (`git branch --show-current`, `git rev-parse HEAD`, `git diff`, `sha256sum`), mantendo rigorosamente o mesmo contrato de arquivos e flags da especificação SDD v2.
- Nunca altere flags YAML (`approved`, `implemented`) sem a confirmação explícita do usuário ou sem cumprir todos os critérios da etapa correspondente.
- Os comandos oficiais de testes completos (`SDD_TEST_CMD`) e linter/análise estática (`SDD_CHECK_CMD`) devem estar declarados no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`) da raiz. Se `AGENTS.md` ou `SDD_TEST_CMD` ainda não existir em um repositório greenfield, avise o usuário antes de entrar em etapas de teste/implementação (`sdd-tdd`, `sdd-implementation`, `sdd-refactor`). Nunca chute o runner de testes.
- Progressive Disclosure arquitetural: projetos SDD mantêm suas regras de arquitetura em `docs/references/architecture.md` (referenciado no `AGENTS.md` / `CLAUDE.md`). As etapas `sdd-planning`, `sdd-breakdown`, `sdd-implementation` e `sdd-refactor` devem consultar essa referência obrigatoriamente quando ela existir (ou consultar `sdd-notes-reference` durante o bootstrap do `py-sdd-toolkit`).
- Política de Git e Branch por Épico: cada épico (`specs/<epico>/`) deve estar na branch Git de nome exato `<epico>` (verifique via `git branch --show-current`). Se estiver em `main`/`master` ou em outra branch, PARE e oriente o usuário humano a trocar/criar a branch. NUNCA execute `git commit`, `git push`, `git checkout` ou `git reset`. Trocas de branch e commits (1 commit por task) são feitos exclusivamente pelo usuário humano. Ao fim de cada task verde, sugira um checkpoint humano de commit.

## 2. Estrutura Canônica de Diretórios
```text
specs/<epico>/<NN_nome_spec>/
├── IDEACAO.md
├── MOCK.md               (apenas se requires_ui_mock: true)
├── mock.html             (apenas se requires_ui_mock: true)
├── CODIGO_RELACIONADO.md (artefato utilitário gerado/atualizado por sdd-code-discovery)
├── SPEC.md               (contrato macro único com spec_version, base_commit, registro de versões e painel de tasks)
├── REVIEW.md             (relatório enxuto dividido em Bugfixes e Refatoração)
└── tasks/
    └── <NN_nome_task>/
        ├── TASK.md       (frontmatter com task_type: task | bugfix | refactor | docs | config | deploy, requires_tests e spec_version: <N>)
        └── TESTS.md      (apenas quando requires_tests: true — obrigatório em task/bugfix; opcional em docs/config/deploy; proibido em refactor e quando requires_tests: false)
```

## 3. Máquina de Estados (Inspeção Direta de `specs/`)
Antes de decidir a etapa, execute `git branch --show-current` para identificar o `<epico>` ativo e inspecione os arquivos e frontmatters YAML em `specs/<epico>/<spec>/`:
1. Sem pasta da spec ou `IDEACAO.md` ausente / com `approved: false` -> despachar para `sdd-ideation`.
2. `IDEACAO.md` com `approved: true`, `requires_ui_mock: true` e `MOCK.md` ausente ou `approved: false` -> despachar para `sdd-ui-mock`.
3. Pré-requisitos aprovados e `SPEC.md` ausente, com `approved: false` ou com `needs_review: true` -> despachar para `sdd-planning` (criação ou revisão obrigatória de spec impactada antes do breakdown).
4. `SPEC.md` com `approved: true` e `needs_review` ausente ou `false`, sem tasks criadas em `tasks/` (ou pedido explícito de novas tasks / bugfix / refactor / fast-track / conversão de itens `[x]` no `REVIEW.md`) -> despachar para `sdd-breakdown`.
5. Task pendente (`implemented: false`, com todas as `depends_on` já com `implemented: true`) cuja política exige TDD — isto é, `task_type: task | bugfix` (onde `requires_tests: true` é obrigatório; se `requires_tests: false`, PARE e reporte estado corrompido) ou `task_type: docs | config | deploy` com `requires_tests: true` — e `TESTS.md` ausente, `approved: false` ou `implemented: false` -> despachar para `sdd-tdd` na task selecionada.
6. Task pendente (`implemented: false`, com todas as `depends_on` já com `implemented: true`) pronta para implementação:
   - com `requires_tests: true` (`task | bugfix`, ou `docs | config | deploy` com opt-in `requires_tests: true`) e `TESTS.md` com `approved: true` e `implemented: true` -> despachar para `sdd-implementation` na task selecionada;
   - com `task_type: docs | config | deploy`, `requires_tests: false` (default quando omitido) e `TASK.md` com `approved: true` -> validar que `TESTS.md` não existe (se existir, PARE e reporte estado corrompido) e despachar diretamente para `sdd-implementation` (pula `sdd-tdd`).
7. Task pendente (`implemented: false`, com todas as `depends_on` já com `implemented: true`) com `task_type: refactor` e `TASK.md` com `approved: true` -> validar que `TESTS.md` não existe e despachar diretamente para `sdd-refactor` (pula `sdd-tdd`; testes travados por hash).
8. Todas as tasks com `implemented: true` e `REVIEW.md` ausente ou `approved: false` -> despachar para `sdd-review` em sessão limpa.
9. Todas as tasks com `implemented: true` e `REVIEW.md` com `approved: true` sem itens `[x]` pendentes de conversão -> executar `SDD_TEST_CMD` e `SDD_CHECK_CMD`; estando 100% verdes e limpos, atualizar `implemented: true` no frontmatter de `SPEC.md` para fechar a spec.

## 4. Ciclo de Vida da Spec e Fast-Track (Spec-Anchored com Versionamento)
- A `SPEC.md` é a âncora viva da funcionalidade e permanece sempre em um **arquivo único** (nunca são criados arquivos `SPEC_v<N>.md`): bugfixes, refatorações, ajustes documentais/config/deploy e mudanças triviais/incrementais geram novas tasks (`task_type: bugfix`, `refactor`, `task`, `docs`, `config` ou `deploy`) dentro da `SPEC.md` relacionada via `sdd-breakdown` (modo fast-track), sem reabrir ideação.
- Toda `TASK.md` grava no frontmatter YAML a `spec_version` vigente da `SPEC.md` no momento de sua criação, preservando a rastreabilidade entre cada task e a versão do contrato no registro de versões da `SPEC.md`.
- Se uma alteração ou nova task contradisser algum contrato da `SPEC.md` atual:
  - Caso **nenhuma task da spec tenha sido implementada ainda** (`implemented: true` em nenhuma task), a `SPEC.md` é atualizada diretamente no lugar (sem incrementar `spec_version` nem adicionar entrada ao registro de versões), solicitando nova aprovação humana.
  - Caso **ao menos uma task da spec já tenha `implemented: true`**, `sdd-breakdown` mantém a `SPEC.md` como arquivo único (sem criar `SPEC_v<N>.md`), incrementa `spec_version` no frontmatter, registra no **Registro de Versões** (`<!-- SDD-VERSIONS-START -->` ... `<!-- SDD-VERSIONS-END -->`) o que mudou da versão anterior para a nova, redefine `approved: false`, atualiza o contrato e solicita nova aprovação humana antes de seguir.
- Exceção para legado sem spec: se a mudança trivial ou bugfix atingir código antigo sem nenhuma `SPEC.md` relacionada, não crie uma spec artificial sem propósito maior; sinalize ao usuário para avaliar se resolve fora da cerimônia completa do SDD.

## 5. Isolamento de Contexto e Checkpoints
O padrão é executar uma etapa (ou uma task) por sessão. Ao concluir uma etapa e atualizar os artefatos em `specs/`, sugira ao usuário revisar o diff / realizar seu commit humano (quando aplicável) e limpar o contexto (`/clear`) antes de iniciar a próxima etapa.
