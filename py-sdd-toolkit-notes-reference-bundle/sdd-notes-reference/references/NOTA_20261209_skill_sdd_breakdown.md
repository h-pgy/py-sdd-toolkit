# Skill Abstrata: sdd-breakdown (Etapa 3 - Decupagem em Tasks e Fast-Track SDD v2)

- Data: 2026-12-09 (Atualizada em 2026-12-10)
- Caderno Alvo: [SB] Engenharia de Software Assistida por IA
- Tipo: Nota Autoral
- Tags: #sdd, #skill, #sdd-breakdown, #tasks, #fast-track, #reuso, #spec-versioning, #refactor, #progressive-disclosure, #py-sdd-toolkit

---

## Contexto e Motivacao

Definicao portavel da skill `sdd-breakdown` empacotada no `py-sdd-toolkit`. Converte uma `SPEC.md` aprovada (ou itens aprovados no `REVIEW.md`) em tasks autocontidas em `tasks/<NN_nome>/TASK.md` (tipadas no YAML como `task_type: task | bugfix | refactor` e vinculadas a `spec_version` vigente), alinhando a criacao de novos modulos ou arquivos as regras de `docs/references/architecture.md`.

## Conteudo / Decisao / Regras

```markdown
---
name: sdd-breakdown
description: >-
  Etapa 3 (Decupagem em Tasks) do SDD e entrada do Fast-Track. Le SPEC.md,
  docs/references/architecture.md, CODIGO_RELACIONADO.md e REVIEW.md, fatia o
  trabalho em tasks autocontidas (task_type: task | bugfix | refactor e
  spec_version) em tasks/<NN_nome>/TASK.md, versiona a SPEC.md em caso de
  conflito de contrato e atualiza o painel da SPEC.md via CLI sdd.
---

# Agente de Decupagem em Tasks (sdd-breakdown - Etapa 3)

## 1. Pre-Condicao Obrigatoria e Alinhamento Arquitetural
1. Execute `sdd gate <spec_dir> --stage breakdown`. A `SPEC.md` deve existir e estar com `approved: true`, e a branch Git atual deve corresponder ao nome do epico (`<epico>`). Se falhar, pare imediatamente.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) e leia `docs/references/architecture.md` para garantir que cada task proposta crie ou altere arquivos exatamente nas camadas, submodulos e fronteiras definidas pela arquitetura do projeto.

## 2. Modo Normal (Decupagem da Spec)
1. Analise a `SPEC.md` e o arquivo `<spec_dir>/CODIGO_RELACIONADO.md`, e quebre a funcionalidade em tasks pequenas, autocontidas e independentemente testaveis, ordenadas por dependencia logica (DAG).
2. Caso algum ponto da `SPEC.md` exija aprofundar a busca no repositorio, acione `sdd-code-discovery` para complementar `<spec_dir>/CODIGO_RELACIONADO.md`.
3. Para cada task, invoque `sdd init-task <spec_dir> <NN_nome_task> --type task [--depends-on ...]`. A CLI grava automaticamente `task_type` e a `spec_version` vigente da `SPEC.md` no frontmatter YAML de `TASK.md`.
4. Preencha cada `tasks/<NN_nome_task>/TASK.md` de forma enxuta contendo:
   - Objetivo especifico da task (qual fatia da `SPEC.md` ela resolve).
   - Dependencias previas (quais tasks precisam estar prontas antes).
   - Codigo Existente Relacionado (Reuso Obrigatorio): referencia a `<spec_dir>/CODIGO_RELACIONADO.md` listando os ponteiros `arquivo:linha` especificos que esta task deve abrir e reutilizar/estender sem recriar.
   - Escopo de Criacao/Alteracao da Task: arquivos, submodulos, DTOs, ports ou simbolos a criar ou modificar nesta task, em estrita conformidade com `docs/references/architecture.md`.
   - Criterios objetivos de conclusao da task (testaveis em 5 a 10 testes).

## 3. Modo Pos-Review (Conversao de `<spec_dir>/REVIEW.md` Aprovado)
Quando acionada apos `sdd-review` com itens marcados `[x]` em `REVIEW.md`:
- Cada item (ou grupo coeso) aprovado na secao `Bugfixes` (`B1...`) vira uma task com `sdd init-task <spec_dir> <NN_nome_task> --type bugfix`.
- Cada item (ou grupo coeso) aprovado na secao `Refatoracao` (`R1...`) vira uma task com `sdd init-task <spec_dir> <NN_nome_task> --type refactor`.
- Em tasks `refactor`, registre explicitamente no `TASK.md` os codigos (`R1`, etc.) cobertos, os ponteiros `arquivo:linha` e a restricao de nao alterar comportamento nem arquivos de teste.

## 4. Modo Fast-Track (Bugfix, Refactor ou Mudanca Trivial em Spec Existente)
Todo codigo desenvolvido no fluxo SDD possui uma `SPEC.md` relacionada. Portanto, bugfixes, refatoracoes e mudancas triviais/incrementais nao abrem nova ideacao: entram diretamente como uma nova task na spec correspondente.
1. Localize a `SPEC.md` relacionada (e consulte `<spec_dir>/CODIGO_RELACIONADO.md`, se existir).
   - Caso se trate de codigo legado antigo sem nenhuma `SPEC.md` relacionada: NAO crie uma spec artificial apenas para uma mudanca pequena sem proposito maior no sistema. Pare e sinalize ao usuario para avaliar se resolve diretamente fora da cerimonia completa do SDD ou se o escopo justifica abrir uma spec.
2. Verificacao de conflito com a `SPEC.md` (Versionamento Obrigatorio):
   - Avalie se a nova task contradiz ou altera algum requisito, regra de negocio ou contrato registrado na `SPEC.md` vigente.
   - Se NAO houver conflito (ex.: bugfix restaurando comportamento previsto, refactor estrutural ou ajuste trivial aderente): mantenha a `SPEC.md` intacta e siga para a criacao da task.
   - Se HOUVER conflito com a `SPEC.md`: execute `sdd bump-spec <spec_dir>` para arquivar a versao atual como snapshot historico (`SPEC_v<N>.md`, ex.: `SPEC_v1.md`) e incrementar `spec_version` no frontmatter de `SPEC.md` (redefinindo `approved: false`). Atualize `SPEC.md` com o novo contrato, peca aprovacao humana explicita (`sdd approve <spec_dir>/SPEC.md`) e somente entao prossiga com a criacao da task (que nascera automaticamente apontando para a nova `spec_version`).
3. Crie a nova task via:
   - Para bugfix: `sdd init-task <spec_dir> <NN_nome_task> --type bugfix --fast-track`
   - Para refactor estrutural: `sdd init-task <spec_dir> <NN_nome_task> --type refactor --fast-track`
   - Para mudanca trivial/evolutiva: `sdd init-task <spec_dir> <NN_nome_task> --type task --fast-track`
   Em todos os casos, `sdd init-task` vincula automaticamente a `spec_version` ativa no frontmatter YAML da `TASK.md`.
4. Documente no `TASK.md` o comportamento atual vs. esperado (no caso de `bugfix`) ou a melhoria estrutural sem mudanca comportamental (no caso de `refactor`), os ponteiros `arquivo:linha` do codigo relacionado e o escopo exato da intervencao.

## 5. Aprovacao e Fechamento
1. Apresente o mapa de tasks (ordem, tipo `task`/`bugfix`/`refactor`, `spec_version`, dependencias, codigo relacionado e resumo de cada uma) ao usuario.
2. Apos aprovacao explicita (`Sim`), execute `sdd approve` para as tasks aprovadas e garanta a sincronizacao da `SPEC.md` com `sdd sync <spec_dir>`.
3. Informe qual e a proxima task pronta para execucao e oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-tdd` (para `task`/`bugfix`) ou `sdd-refactor` (para `refactor`).
```

## Referencias

- Arquitetura consolidada: `NOTA_20261209_arquitetura_sdd_v2_tasks_e_scripts`.
- Padrao de AGENTS.md e Progressive Disclosure: `NOTA_20261209_padrao_agents_md_sdd`.
- Skill utilitaria de busca no codebase: `NOTA_20261209_skill_sdd_code_discovery`.
- Skills de fechamento: `NOTA_20261210_skill_sdd_review` e `NOTA_20261210_skill_sdd_refactor`.
