# Skill Abstrata: sdd-workflow (Orquestrador Master SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-workflow, #orquestracao, #governanca-deterministica, #aci, #spec-versioning, #review, #refactor, #git-branch, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel e agnostica de stack da skill master `sdd-workflow` empacotada no `py-sdd-toolkit` (materializada em `.agents/skills/sdd-workflow/SKILL.md` ou `.claude/skills/sdd-workflow/SKILL.md`).

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-workflow
description: >-
  Skill master orquestradora do fluxo de Spec-Driven Development (SDD).
  Acione ao iniciar, continuar, diagnosticar ou abrir fast-track de uma
  funcionalidade em specs/<epico>/<spec>/.
---

# Orquestrador SDD (sdd-workflow)

## 1. Principios Obrigatorios
- Voce nao adivinha estado lendo arquivos manualmente e nunca edita flags YAML (`approved`, `implemented`, `test_hash`, `spec_version`, `base_commit`) ou a tabela de tasks na mao.
- Toda leitura de estado, criacao de scaffolding, verificacao de gate, diff consolidado e mutacao de frontmatter passa obrigatoriamente pela CLI deterministica `sdd` (pacote `py-sdd-toolkit`).
- Execucao como caixa-preta (ACI): execute `sdd <comando>` diretamente via terminal (use `--help` ou `--json` quando disponivel), passando caminhos inequivocos a partir da raiz do repositorio. Quando a CLI retornar erro, siga exatamente o comando ou a acao de recuperacao indicada na mensagem.
- Os comandos oficiais de testes completos (`SDD_TEST_CMD`) e linter/analise estatica (`SDD_CHECK_CMD`) devem estar declarados no bloco `<!-- SDD-CONFIG-START -->` do `AGENTS.md` (ou `CLAUDE.md`) da raiz. Se `SDD_TEST_CMD` nao existir ou estiver vazio, pare imediatamente e informe erro ao usuario. Nunca chute o runner de testes.
- Progressive Disclosure arquitetural: projetos SDD mantem suas regras de arquitetura em `docs/references/architecture.md` (referenciado no `AGENTS.md` / `CLAUDE.md`). As etapas de especificacao (`sdd-planning`), decupagem (`sdd-breakdown`), implementacao (`sdd-implementation`) e refatoracao (`sdd-refactor`) devem consultar essa referencia obrigatoriamente ao desenhar ou criar/alterar modulos.
- Politica de Git e Branch por Epico: cada epico (`specs/<epico>/`) deve estar na branch Git de nome exato `<epico>` (verificado em fail-fast pela CLI `sdd`). NUNCA execute `git commit`, `git push` ou `git checkout`. Trocas de branch e commits (1 commit por task) sao feitos exclusivamente pelo usuario humano. Ao fim de cada task verde, sugira um checkpoint humano de commit.

## 2. Estrutura Canonica de Diretorios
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

## 3. Maquina de Estados (via `sdd status` / `sdd next`)
Execute sempre `sdd status <spec_dir> --json` (ou `sdd next <spec_dir> --json`) antes de decidir a etapa:
1. Sem pasta ou `IDEACAO.md` com `approved: false` -> despachar para `sdd-ideation`.
2. `IDEACAO.md` aprovado com `requires_ui_mock: true` e `MOCK.md` ausente ou `approved: false` -> despachar para `sdd-ui-mock`.
3. Pre-requisitos aprovados e `SPEC.md` ausente ou `approved: false` -> despachar para `sdd-planning`.
4. `SPEC.md` aprovado sem tasks criadas (ou pedido explicito de novas tasks / bugfix / refactor / fast-track / conversao de itens aprovados no `REVIEW.md`) -> despachar para `sdd-breakdown`.
5. Task pendente com `task_type: task | bugfix` e `TESTS.md` ausente, `approved: false` ou `implemented: false` -> despachar para `sdd-tdd` na task selecionada.
6. Task pendente com `task_type: task | bugfix` e `TESTS.md` aprovado + implementado -> despachar para `sdd-implementation` na task selecionada.
7. Task pendente com `task_type: refactor` e `TASK.md` aprovado -> despachar diretamente para `sdd-refactor` (pula `sdd-tdd`; testes travados por hash).
8. Todas as tasks com `implemented: true` e `REVIEW.md` ausente ou `approved: false` -> despachar para `sdd-review` em sessao limpa.
9. Todas as tasks com `implemented: true` e `REVIEW.md` aprovado sem itens pendentes para converter -> executar `sdd mark-implemented <spec_dir>/SPEC.md --run-tests` para fechar a spec (rodando suite completa e linter).

## 4. Ciclo de Vida da Spec e Fast-Track (Spec-Anchored com Versionamento)
- A `SPEC.md` e a ancora viva da funcionalidade: bugfixes, refatoracoes e mudancas triviais/incrementais geram novas tasks (`task_type: bugfix`, `task_type: refactor` ou `task_type: task`) dentro da `SPEC.md` relacionada via `sdd-breakdown --fast-track`, sem reabrir ideacao.
- Toda `TASK.md` grava automaticamente no frontmatter YAML a `spec_version` vigente da `SPEC.md` no momento de sua criacao (via `sdd init-task`), preservando a rastreabilidade entre cada task e a versao do contrato.
- Se a nova task contradisser algum contrato da `SPEC.md` atual, `sdd-breakdown` executa `sdd bump-spec <spec_dir>` para salvar a versao anterior (`SPEC_v<N>.md`), atualiza `SPEC.md` e solicita nova aprovacao humana antes de seguir.
- Excecao para legado sem spec: se a mudanca trivial ou bugfix atingir codigo antigo sem nenhuma `SPEC.md` relacionada, nao crie uma spec artificial sem proposito maior; sinalize ao usuario para avaliar se resolve fora da cerimonia completa do SDD.

## 5. Isolamento de Contexto e Checkpoints
O padrao e executar uma etapa (ou uma task) por sessao. Ao concluir uma etapa e registrar o estado via `sdd`, sugira ao usuario revisar o diff/realizar seu commit humano (quando aplicavel) e limpar o contexto (`/clear`) antes de iniciar a proxima etapa.
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Empacotamento e CLI: `NOTA_20261210_empacotamento_shipping_cli_pypi`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Novas skills de fechamento: `NOTA_20261210_skill_sdd_review` e `NOTA_20261210_skill_sdd_refactor`.
