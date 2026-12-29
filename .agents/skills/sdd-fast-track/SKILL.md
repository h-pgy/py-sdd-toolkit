---
name: sdd-fast-track
description: >-
  Mudança pequena do SDD em uma sessão e com uma aprovação, em modo manual (sem
  CLI). Acione para bugfix ou chore (documentação, configuração, deploy) que
  não muda o contrato de uma SPEC.md existente.
---

# Fast-track (`sdd-fast-track`)

Vale para `bugfix` ou `chore` de um assunto só, sem limite de arquivos, que não contradiz o escopo, os contratos nem os critérios de aceite da `SPEC.md`. Se não couber, mesmo no meio da correção, pare e use `sdd-breakdown`, seção 5. Se a task já existe, retome do passo que falta.

1. Ache a spec dona do código, confirme-a com o usuário e confira nela o gate comum (`sdd-workflow`, seção 3), com a `SPEC.md` em `approved` ou `done`. Rode `SDD_TEST_CMD`: a suíte precisa estar verde, fora falha explicada. Leia só os guias do que vai mudar (tabela do `AGENTS.md`).
2. Crie a task:
   - pasta `tasks/<EE>_<SS>_<TT>_<nome>/`, com o próximo `TT` livre;
   - linha dela no painel da `SPEC.md`, em `draft`;
   - se ela vem de um item do `REVIEW.md`, a anotação ao lado do item, como em `sdd-breakdown`, seção 5.
3. Escreva a `TASK.md` com frontmatter (`status: draft`, `task_type`, `fast_track: true`, `spec_version`, `depends_on`, `allowed_existing_files`) e, em poucas linhas:
   - o que acontece hoje e o que deveria acontecer;
   - a causa, com `arquivo:linha`;
   - a correção em código e os arquivos que ela toca;
   - em `bugfix`, o teste que falha antes e passa depois;
   - os testes existentes que mudam e por quê, porque o "Sim" também autoriza a mudança neles.
4. Peça a única aprovação: `Sim`, `Não` ou `detalhar`.
   - `detalhar`: escreva o trecho completo na `TASK.md`, como em `sdd-task-review`, e pergunte de novo.
   - Pedido de ajuste: mude a `TASK.md` e pergunte de novo.
   - Desistência: remova a pasta da task, a linha do painel e a anotação no `REVIEW.md`, como em `sdd-breakdown`, seção 5.
5. Com o "Sim", nesta ordem: volte a `SPEC.md` de `done` para `approved`; volte o `REVIEW.md` de `approved` para `draft` (preservando `reviewed_commit`); ponha a `TASK.md` em `approved`.
6. Em `bugfix`, escreva o teste no arquivo de teste da unidade, confirme que falha pelo motivo descrito e trave-o (seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`).
7. Faça só a correção aprovada, com `# sdd-task: <caminho da TASK.md>` no topo dos arquivos de código novos e editados em `src/`.
8. Rode `SDD_TEST_CMD` e `SDD_CHECK_CMD` até passarem. Depois de 3 tentativas sem avanço, pare e mostre o diagnóstico.
9. Se `<spec_dir>/tests.sha256` existir, confira com `sha256sum -c <spec_dir>/tests.sha256`. Ponha a `TASK.md` em `done` e atualize o painel da `SPEC.md`.

A revisão vem depois, em `sdd-review`, e pode juntar vários fast-tracks.
