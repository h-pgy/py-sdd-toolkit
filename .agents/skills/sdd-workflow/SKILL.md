---
name: sdd-workflow
description: >-
  Skill master orquestradora do fluxo de Spec-Driven Development (SDD) em modo
  Fase 0 (Bootstrap sem CLI). Acione ao iniciar, continuar, diagnosticar ou
  abrir fast-track de uma funcionalidade em specs/<epico>/<spec>/.
---

# Orquestrador SDD (sdd-workflow - Fase 0 Bootstrap)

## 1. Principios Obrigatorios
- Modo Fase 0 (Bootstrap sem CLI): a CLI deterministica `sdd` ainda nao existe. Toda leitura de estado, criacao de scaffolding, verificacao de gates, diff consolidado e atualizacao de frontmatter YAML e tabela de tasks e feita diretamente sobre os arquivos em `specs/` e comandos nativos somente leitura (`git branch --show-current`, `git rev-parse HEAD`, `git diff`, `sha256sum`), mantendo rigorosamente o mesmo contrato de arquivos e flags da especificacao SDD v2.
- Nunca altere flags YAML (`approved`, `implemented`) sem a confirmacao explicita do usuario ou sem cumprir todos os criterios da etapa correspondente.
- Os comandos oficiais de testes completos (`SDD_TEST_CMD`) e linter/analise estatica (`SDD_CHECK_CMD`) devem estar declarados no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`) da raiz. Se `AGENTS.md` ou `SDD_TEST_CMD` ainda nao existir em um repositorio greenfield, avise o usuario antes de entrar em etapas de teste/implementacao (`sdd-tdd`, `sdd-implementation`, `sdd-refactor`). Nunca chute o runner de testes.
- Progressive Disclosure arquitetural: projetos SDD mantem suas regras de arquitetura em `docs/references/architecture.md` (referenciado no `AGENTS.md` / `CLAUDE.md`). As etapas `sdd-planning`, `sdd-breakdown`, `sdd-implementation` e `sdd-refactor` devem consultar essa referencia obrigatoriamente quando ela existir (ou consultar `sdd-notes-reference` durante o bootstrap do `py-sdd-toolkit`).
- Politica de Git e Branch por Epico: cada epico (`specs/<epico>/`) deve estar na branch Git de nome exato `<epico>` (verifique via `git branch --show-current`). Se estiver em `main`/`master` ou em outra branch, PARE e oriente o usuario humano a trocar/criar a branch. NUNCA execute `git commit`, `git push`, `git checkout` ou `git reset`. Trocas de branch e commits (1 commit por task) sao feitos exclusivamente pelo usuario humano. Ao fim de cada task verde, sugira um checkpoint humano de commit.

## 2. Estrutura Canonica de Diretorios
```text
specs/<epico>/<NN_nome_spec>/
├── IDEACAO.md
├── MOCK.md               (apenas se requires_ui_mock: true)
├── mock.html             (apenas se requires_ui_mock: true)
├── CODIGO_RELACIONADO.md (artefato utilitario gerado/atualizado por sdd-code-discovery)
├── SPEC.md               (contrato macro ativo com spec_version e base_commit + painel de tasks)
├── SPEC_v<N>.md          (snapshots historicos de versoes anteriores, se houver)
├── REVIEW.md             (relatorio enxuto dividido em Bugfixes e Refatoracao)
└── tasks/
    └── <NN_nome_task>/
        ├── TASK.md       (frontmatter com task_type: task | bugfix | refactor e spec_version: <N>)
        └── TESTS.md      (apenas para task_type: task | bugfix)
```

## 3. Maquina de Estados (Inspecao Direta de `specs/`)
Antes de decidir a etapa, execute `git branch --show-current` para identificar o `<epico>` ativo e inspecione os arquivos e frontmatters YAML em `specs/<epico>/<spec>/`:
1. Sem pasta da spec ou `IDEACAO.md` ausente / com `approved: false` -> despachar para `sdd-ideation`.
2. `IDEACAO.md` com `approved: true`, `requires_ui_mock: true` e `MOCK.md` ausente ou `approved: false` -> despachar para `sdd-ui-mock`.
3. Pre-requisitos aprovados e `SPEC.md` ausente ou `approved: false` -> despachar para `sdd-planning`.
4. `SPEC.md` com `approved: true` sem tasks criadas em `tasks/` (ou pedido explicito de novas tasks / bugfix / refactor / fast-track / conversao de itens `[x]` no `REVIEW.md`) -> despachar para `sdd-breakdown`.
5. Task pendente (`implemented: false`, com todas as `depends_on` ja com `implemented: true`) com `task_type: task | bugfix` e `TESTS.md` ausente, `approved: false` ou `implemented: false` -> despachar para `sdd-tdd` na task selecionada.
6. Task pendente (`implemented: false`) com `task_type: task | bugfix` e `TESTS.md` com `approved: true` e `implemented: true` -> despachar para `sdd-implementation` na task selecionada.
7. Task pendente (`implemented: false`) com `task_type: refactor` e `TASK.md` com `approved: true` -> despachar diretamente para `sdd-refactor` (pula `sdd-tdd`; testes travados por hash).
8. Todas as tasks com `implemented: true` e `REVIEW.md` ausente ou `approved: false` -> despachar para `sdd-review` em sessao limpa.
9. Todas as tasks com `implemented: true` e `REVIEW.md` com `approved: true` sem itens `[x]` pendentes de conversao -> executar `SDD_TEST_CMD` e `SDD_CHECK_CMD`; estando 100% verdes e limpos, atualizar `implemented: true` no frontmatter de `SPEC.md` para fechar a spec.

## 4. Ciclo de Vida da Spec e Fast-Track (Spec-Anchored com Versionamento)
- A `SPEC.md` e a ancora viva da funcionalidade: bugfixes, refatoracoes e mudancas triviais/incrementais geram novas tasks (`task_type: bugfix`, `task_type: refactor` ou `task_type: task`) dentro da `SPEC.md` relacionada via `sdd-breakdown` (modo fast-track), sem reabrir ideacao.
- Toda `TASK.md` grava no frontmatter YAML a `spec_version` vigente da `SPEC.md` no momento de sua criacao, preservando a rastreabilidade entre cada task e a versao do contrato.
- Se a nova task contradisser algum contrato da `SPEC.md` atual, `sdd-breakdown` salva a versao anterior como `SPEC_v<N>.md`, incrementa `spec_version` na `SPEC.md`, redefine `approved: false`, atualiza o contrato e solicita nova aprovacao humana antes de seguir.
- Excecao para legado sem spec: se a mudanca trivial ou bugfix atingir codigo antigo sem nenhuma `SPEC.md` relacionada, nao crie uma spec artificial sem proposito maior; sinalize ao usuario para avaliar se resolve fora da cerimonia completa do SDD.

## 5. Isolamento de Contexto e Checkpoints
O padrao e executar uma etapa (ou uma task) por sessao. Ao concluir uma etapa e atualizar os artefatos em `specs/`, sugira ao usuario revisar o diff / realizar seu commit humano (quando aplicavel) e limpar o contexto (`/clear`) antes de iniciar a proxima etapa.
