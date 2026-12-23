---
name: sdd-breakdown
description: >-
  Etapa 3 (Decupagem em Tasks) do SDD e entrada do Fast-Track em modo Fase 0
  (Bootstrap sem CLI). Lê SPEC.md, docs/references/architecture.md,
  CODIGO_RELACIONADO.md e REVIEW.md, fatia o trabalho em tasks autocontidas
  (task_type: task | bugfix | refactor | docs | config | deploy, requires_tests
  e spec_version) em tasks/<NN_nome>/TASK.md, atualiza a versão e o registro de
  versões da SPEC.md (arquivo único) em caso de conflito de contrato e atualiza
  o painel da SPEC.md.
---

# Agente de Decupagem em Tasks (sdd-breakdown - Etapa 3 - Fase 0 Bootstrap)

## 1. Pré-Condição Obrigatória e Alinhamento Arquitetural
1. Valide antes de iniciar (gate manual):
   - `git branch --show-current` corresponde ao nome exato do `<epico>` e não é `main`/`master`.
   - `<spec_dir>/SPEC.md` existe e tem `approved: true` no frontmatter YAML.
   - `<spec_dir>/SPEC.md` não possui `needs_review: true` no frontmatter YAML (se possuir, PARE imediatamente e oriente o usuário a executar `sdd-planning` para revisar e conciliar a `SPEC.md` antes da decupagem).
   - Se qualquer pré-condição falhar, PARE imediatamente e informe o bloqueio ao usuário.
2. Consulte `AGENTS.md` (ou `CLAUDE.md`) e leia `docs/references/architecture.md`, `docs/references/architecture_standard/README.md` e `docs/references/code_conventions/README.md` (quando existirem; durante o bootstrap inicial deste repositório, consulte também `sdd-notes-reference`) para garantir que cada task proposta crie ou altere arquivos exatamente nas camadas, submódulos e fronteiras definidas pela arquitetura e convenções do projeto.

## 2. Modo Normal (Decupagem da Spec)
1. Analise a `SPEC.md` e o arquivo `<spec_dir>/CODIGO_RELACIONADO.md`, e quebre a funcionalidade em tasks pequenas, autocontidas e independentemente testáveis, ordenadas por dependência lógica acíclica (DAG).
2. Caso algum ponto da `SPEC.md` exija aprofundar a busca no repositório, acione `sdd-code-discovery` para complementar `<spec_dir>/CODIGO_RELACIONADO.md`.
3. Para cada task, crie `<spec_dir>/tasks/<NN_nome_task>/TASK.md` com o frontmatter YAML canônico, herdando a `spec_version` vigente da `SPEC.md`:
   ```yaml
   ---
   approved: false
   implemented: false
   task_type: task # task | bugfix | refactor | docs | config | deploy
   requires_tests: true # obrigatório true em task/bugfix; default false (opt-in true) em docs/config/deploy; false em refactor
   spec_version: <N>
   depends_on: []
   allowed_wiring_files: []
   allowed_existing_files: []
   fast_track: false
   ---
   ```
   - **Política de `task_type` e `requires_tests` (trava assimétrica):**
     - `task` e `bugfix`: **`requires_tests: true` é obrigatório** (nunca pode ser `false`).
     - `docs` (documentação, guias, `README`, `docs/references/`, skills), `config` (ferramentas, CI, linter, `pyproject.toml`, `.env` templates) e `deploy` (pipelines de release, Docker, manifestos/scripts de deploy): **`requires_tests: false` por padrão** (isentos de `sdd-tdd`), podendo ser elevados explicitamente para `requires_tests: true` caso a task inclua lógica ou script executável testável. NUNCA classifique código de negócio/produção como `docs`, `config` ou `deploy` para contornar TDD.
     - `refactor`: `requires_tests: false` (pula `sdd-tdd`; testes existentes permanecem travados por hash).
   - Preencha `depends_on` com os identificadores das tasks prévias (ex.: `["01_nome_task"]`), `allowed_wiring_files` com arquivos de composição/roteamento (*wiring*) ou documentação/configuração existentes que a task precisa editar (ex.: `__init__.py`, `app/context.py`, `router.py`, arquivos em `docs/`), e `allowed_existing_files` exclusivamente quando uma `task_type: task` precisar alterar um arquivo `.py` já existente fora do *wiring* (por extensão necessária ou conflito com código já desenvolvido), sempre justificando explicitamente no corpo da `TASK.md` para autorização humana.
4. Preencha cada `TASK.md` de forma enxuta contendo:
   - Objetivo específico da task (qual fatia da `SPEC.md` ela resolve).
   - Dependências prévias (quais tasks precisam estar prontas antes).
   - Código Existente Relacionado (Reuso Obrigatório): referência a `<spec_dir>/CODIGO_RELACIONADO.md` listando os ponteiros `arquivo:linha` específicos que esta task deve abrir e reutilizar/estender sem recriar.
   - Escopo de Criação/Alteração da Task (em estrita conformidade com `docs/references/architecture.md`), estruturado em:
     1. **Árvore de localização dos arquivos** em bloco ` ```text ``` ` indicando `[C]` (criação) ou `[A]` (alteração — `allowed_wiring_files` ou `allowed_existing_files`) e comentário curto do papel de cada arquivo na própria linha; mantenha a coluna do `#` alinhada em toda a árvore e quebre comentários mais longos nas linhas seguintes mantendo o alinhamento exato na mesma coluna do `#` (evitando linhas longas).
     2. **Parágrafo curto opcional** abaixo da árvore apenas quando houver informações adicionais relevantes (ex.: detalhes de wiring, restrições ou observações que não caibam no comentário da árvore), sem tabela redundante — **obrigatório** quando `allowed_existing_files` não estiver vazio, explicando objetivamente por que cada arquivo existente fora do *wiring* precisa ser alterado e qual é o escopo exato da mudança.
   - Contratos e Snippets de Referência: blocos de código curtos e tipados exibindo **os contratos públicos** (assinaturas de classes, métodos, protocolos, enums, exceções e campos/tipos de DTOs) e **os métodos/funções que implementam a lógica central** da task (ex.: validadores de invariantes, algoritmos-chave, fluxo principal de execução/rollback ou despacho), omitindo boilerplate repetitivo para facilitar a revisão humana antes do TDD.
   - Critérios objetivos de conclusão da task: testáveis em 5 a 10 testes quando `requires_tests: true`, ou checklist objetivo e verificável (sem testes artificiais) quando `requires_tests: false`.

## 3. Modo Pós-Review (Conversão de `<spec_dir>/REVIEW.md` Aprovado)
Quando acionada após `sdd-review` com `REVIEW.md` (`approved: true`) contendo itens marcados `[x]`:
- Cada item (ou grupo coeso) aprovado na seção `Bugfixes` (`B1...`) vira uma task em `tasks/<NN_nome_task>/TASK.md` com `task_type: bugfix` e `spec_version` vigente da `SPEC.md`.
- Cada item (ou grupo coeso) aprovado na seção `Refatoração` (`R1...`) vira uma task em `tasks/<NN_nome_task>/TASK.md` com `task_type: refactor` e `spec_version` vigente da `SPEC.md`.
- Em tasks `refactor`, registre explicitamente no `TASK.md` os códigos (`R1`, etc.) cobertos, os ponteiros `arquivo:linha` e a restrição de não alterar comportamento nem arquivos de teste.

## 4. Modo Fast-Track (Bugfix, Refactor ou Mudança Trivial em Spec Existente)
Todo código desenvolvido no fluxo SDD possui uma `SPEC.md` relacionada. Portanto, bugfixes, refatorações e mudanças triviais/incrementais não abrem nova ideação: entram diretamente como uma nova task na spec correspondente.
1. Localize a `SPEC.md` relacionada (e consulte `<spec_dir>/CODIGO_RELACIONADO.md`, se existir).
   - Caso se trate de código legado antigo sem nenhuma `SPEC.md` relacionada: NÃO crie uma spec artificial apenas para uma mudança pequena sem propósito maior no sistema. Pare e sinalize ao usuário para avaliar se resolve diretamente fora da cerimônia completa do SDD ou se o escopo justifica abrir uma spec.
2. Verificação de conflito com a `SPEC.md` (Versionamento em Arquivo Único — aplicável também a qualquer revisão de contrato durante o breakdown):
   - Avalie se a nova task contradiz ou altera algum requisito, regra de negócio ou contrato registrado na `SPEC.md` vigente.
   - Se NÃO houver conflito (ex.: bugfix restaurando comportamento previsto, refactor estrutural ou ajuste trivial aderente): mantenha a `SPEC.md` intacta e siga para a criação da task.
   - Se HOUVER conflito com a `SPEC.md`:
     - **Se nenhuma task da spec tiver sido implementada ainda (`implemented: true` ausente em todas as tasks):** atualize `<spec_dir>/SPEC.md` diretamente no lugar (sem incrementar `spec_version` nem adicionar entrada ao registro de versões), redefina `approved: false`, peça aprovação humana explícita (`Sim / Não`) e, após aprovação, restaure `approved: true`.
     - **Se ao menos uma task da spec já tiver `implemented: true`:**
       1. Mantenha `<spec_dir>/SPEC.md` como um **arquivo único** (NUNCA crie cópias ou snapshots `SPEC_v<N>.md`).
       2. Incremente `spec_version` no frontmatter de `<spec_dir>/SPEC.md` e redefina `approved: false`.
       3. Atualize o corpo de `<spec_dir>/SPEC.md` com o novo contrato e adicione uma nova linha no **Registro de Versões** (entre `<!-- SDD-VERSIONS-START -->` e `<!-- SDD-VERSIONS-END -->`, criando a seção caso ainda não exista na spec) descrevendo objetivamente o que mudou da versão anterior para a nova.
       4. Peça aprovação humana explícita (`Sim / Não`) e, após aprovação, atualize `approved: true` em `SPEC.md`. Somente então prossiga com a criação da task (vinculada à nova `spec_version`).
3. Crie a nova `tasks/<NN_nome_task>/TASK.md` com `fast_track: true`, `spec_version` ativa, `task_type: bugfix | refactor | task | docs | config | deploy` e `requires_tests` compatível com a política do `task_type`.
4. Documente no `TASK.md` o comportamento atual vs. esperado (no caso de `bugfix`) ou a melhoria estrutural sem mudança comportamental (no caso de `refactor`), os ponteiros `arquivo:linha` do código relacionado e o escopo exato da intervenção.

## 5. Aprovação, Sincronização do Painel e Fechamento
1. Apresente o mapa de tasks (ordem, tipo `task`/`bugfix`/`refactor`/`docs`/`config`/`deploy`, `requires_tests`, `spec_version`, dependências, código relacionado e resumo de cada uma — destacando explicitamente toda task com `requires_tests: false` e toda task `task_type: task` que declare `allowed_existing_files`, listando os arquivos existentes e o motivo da alteração) ao usuário e peça aprovação explícita (`Sim / Não`).
2. Após confirmação explícita (`Sim`):
   - Atualize `approved: true` no frontmatter de cada `TASK.md` aprovada.
   - Sincronize manualmente a tabela entre `<!-- SDD-TASKS-START -->` e `<!-- SDD-TASKS-END -->` na `SPEC.md` listando todas as tasks (`Task`, `Tipo`, `Spec Version`, `Depende de`, `Status`).
3. NUNCA execute `git commit`. Informe qual é a próxima task pronta para execução e oriente o usuário a limpar o contexto (`/clear`) antes de iniciar `sdd-tdd` (quando `requires_tests: true`), `sdd-implementation` (para `docs`/`config`/`deploy` com `requires_tests: false`) ou `sdd-refactor` (para `refactor`).
