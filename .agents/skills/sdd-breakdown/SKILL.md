---
name: sdd-breakdown
description: >-
  Etapa 3 (Decupagem em Tasks) do SDD e entrada do Fast-Track em modo Fase 0
  (Bootstrap sem CLI). Le SPEC.md, docs/references/architecture.md,
  CODIGO_RELACIONADO.md e REVIEW.md, fatia o trabalho em tasks autocontidas
  (task_type: task | bugfix | refactor e spec_version) em
  tasks/<NN_nome>/TASK.md, versiona a SPEC.md em caso de conflito de contrato
  e atualiza o painel da SPEC.md.
---

# Agente de Decupagem em Tasks (sdd-breakdown - Etapa 3 - Fase 0 Bootstrap)

## 1. Pre-Condicao Obrigatoria e Alinhamento Arquitetural
1. Valide antes de iniciar (gate manual):
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e nao e `main`/`master`.
   - `<spec_dir>/SPEC.md` existe e tem `approved: true` no frontmatter YAML.
   - Se qualquer pre-condicao falhar, PARE imediatamente e informe o bloqueio ao usuario.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) e leia `docs/references/architecture.md`, `docs/references/architecture_standard/README.md` e `docs/references/code_conventions/README.md` (quando existirem; durante o bootstrap inicial deste repositorio, consulte tambem `sdd-notes-reference`) para garantir que cada task proposta crie ou altere arquivos exatamente nas camadas, submodulos e fronteiras definidas pela arquitetura e convencoes do projeto.

## 2. Modo Normal (Decupagem da Spec)
1. Analise a `SPEC.md` e o arquivo `<spec_dir>/CODIGO_RELACIONADO.md`, e quebre a funcionalidade em tasks pequenas, autocontidas e independentemente testaveis, ordenadas por dependencia logica aciclica (DAG).
2. Caso algum ponto da `SPEC.md` exija aprofundar a busca no repositorio, acione `sdd-code-discovery` para complementar `<spec_dir>/CODIGO_RELACIONADO.md`.
3. Para cada task, crie `<spec_dir>/tasks/<NN_nome_task>/TASK.md` com o frontmatter YAML canonico, herdando a `spec_version` vigente da `SPEC.md`:
   ```yaml
   ---
   approved: false
   implemented: false
   task_type: task
   spec_version: <N>
   depends_on: []
   allowed_wiring_files: []
   fast_track: false
   ---
   ```
   (Preencha `depends_on` com os identificadores das tasks previas, ex.: `["01_nome_task"]`, e `allowed_wiring_files` com eventuais arquivos de integracao/fachada que a task precisa editar, ex.: `__init__.py`, `app/context.py`, `router.py`.)
4. Preencha cada `TASK.md` de forma enxuta contendo:
   - Objetivo especifico da task (qual fatia da `SPEC.md` ela resolve).
   - Dependencias previas (quais tasks precisam estar prontas antes).
   - Codigo Existente Relacionado (Reuso Obrigatorio): referencia a `<spec_dir>/CODIGO_RELACIONADO.md` listando os ponteiros `arquivo:linha` especificos que esta task deve abrir e reutilizar/estender sem recriar.
   - Escopo de Criacao/Alteracao da Task: arquivos, submodulos, DTOs, ports ou simbolos a criar ou modificar nesta task, em estrita conformidade com `docs/references/architecture.md`.
   - Criterios objetivos de conclusao da task (testaveis em 5 a 10 testes).

## 3. Modo Pos-Review (Conversao de `<spec_dir>/REVIEW.md` Aprovado)
Quando acionada apos `sdd-review` com `REVIEW.md` (`approved: true`) contendo itens marcados `[x]`:
- Cada item (ou grupo coeso) aprovado na secao `Bugfixes` (`B1...`) vira uma task em `tasks/<NN_nome_task>/TASK.md` com `task_type: bugfix` e `spec_version` vigente da `SPEC.md`.
- Cada item (ou grupo coeso) aprovado na secao `Refatoracao` (`R1...`) vira uma task em `tasks/<NN_nome_task>/TASK.md` com `task_type: refactor` e `spec_version` vigente da `SPEC.md`.
- Em tasks `refactor`, registre explicitamente no `TASK.md` os codigos (`R1`, etc.) cobertos, os ponteiros `arquivo:linha` e a restricao de nao alterar comportamento nem arquivos de teste.

## 4. Modo Fast-Track (Bugfix, Refactor ou Mudanca Trivial em Spec Existente)
Todo codigo desenvolvido no fluxo SDD possui uma `SPEC.md` relacionada. Portanto, bugfixes, refatoracoes e mudancas triviais/incrementais nao abrem nova ideacao: entram diretamente como uma nova task na spec correspondente.
1. Localize a `SPEC.md` relacionada (e consulte `<spec_dir>/CODIGO_RELACIONADO.md`, se existir).
   - Caso se trate de codigo legado antigo sem nenhuma `SPEC.md` relacionada: NAO crie uma spec artificial apenas para uma mudanca pequena sem proposito maior no sistema. Pare e sinalize ao usuario para avaliar se resolve diretamente fora da cerimonia completa do SDD ou se o escopo justifica abrir uma spec.
2. Verificacao de conflito com a `SPEC.md` (Versionamento Obrigatorio):
   - Avalie se a nova task contradiz ou altera algum requisito, regra de negocio ou contrato registrado na `SPEC.md` vigente.
   - Se NAO houver conflito (ex.: bugfix restaurando comportamento previsto, refactor estrutural ou ajuste trivial aderente): mantenha a `SPEC.md` intacta e siga para a criacao da task.
   - Se HOUVER conflito com a `SPEC.md`:
     1. Copie a `SPEC.md` atual como snapshot historico `<spec_dir>/SPEC_v<N>.md` (ex.: `SPEC_v1.md`).
     2. Incremente `spec_version` no frontmatter de `<spec_dir>/SPEC.md` e redefina `approved: false`.
     3. Atualize `SPEC.md` com o novo contrato, peca aprovacao humana explicita (`Sim / Nao`) e, apos aprovacao, atualize `approved: true` em `SPEC.md`. Somente entao prossiga com a criacao da task (vinculada a nova `spec_version`).
3. Crie a nova `tasks/<NN_nome_task>/TASK.md` com `fast_track: true`, `spec_version` ativa e `task_type: bugfix | refactor | task`.
4. Documente no `TASK.md` o comportamento atual vs. esperado (no caso de `bugfix`) ou a melhoria estrutural sem mudanca comportamental (no caso de `refactor`), os ponteiros `arquivo:linha` do codigo relacionado e o escopo exato da intervencao.

## 5. Aprovacao, Sincronizacao do Painel e Fechamento
1. Apresente o mapa de tasks (ordem, tipo `task`/`bugfix`/`refactor`, `spec_version`, dependencias, codigo relacionado e resumo de cada uma) ao usuario e peca aprovacao explicita (`Sim / Nao`).
2. Apos confirmacao explicita (`Sim`):
   - Atualize `approved: true` no frontmatter de cada `TASK.md` aprovada.
   - Sincronize manualmente a tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` na `SPEC.md` listando todas as tasks (`Task`, `Tipo`, `Spec Version`, `Depende de`, `Status`).
3. NUNCA execute `git commit`. Informe qual e a proxima task pronta para execucao e oriente o usuario a limpar o contexto (`/clear`) antes de iniciar `sdd-tdd` (para `task`/`bugfix`) ou `sdd-refactor` (para `refactor`).
