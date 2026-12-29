---
name: sdd-fast-track
description: >-
  Mudança pequena do SDD em uma sessão e com uma aprovação, em modo manual (sem
  CLI). Acione para bugfix ou chore (documentação, configuração, deploy) que
  não muda o contrato de uma SPEC.md existente.
---

# Fast-track (`sdd-fast-track`)

Vale para `bugfix` ou `chore` que cabe em uma task e não contradiz o escopo, os contratos nem os critérios de aceite da `SPEC.md`. Se não couber, pare e use `sdd-breakdown`. Se a task já existe, retome do passo que falta.

1. Confira o gate comum (`sdd-workflow`, seção 3), com a `SPEC.md` em `approved` ou `done`. Rode `SDD_TEST_CMD`: a suíte precisa estar verde (ou falhando só no teste deste `bugfix`, em retomada). Leia só os guias do que vai mudar (tabela do `AGENTS.md`).
2. Crie a `TASK.md` com frontmatter (`status: draft`, `task_type`, `fast_track: true`, `spec_version`, `depends_on`, `allowed_existing_files`) e, em poucas linhas:
   - o que acontece hoje e o que deveria acontecer;
   - a causa, com `arquivo:linha`;
   - a correção em código e os arquivos que ela toca;
   - em `bugfix`, o teste que falha antes e passa depois.
3. Peça a única aprovação: `Sim`, `Não` ou `detalhar`. Com o "Não", remova a `TASK.md` em `draft` recém-criada. Com o "Sim", ponha a `TASK.md` em `approved`; se `SPEC.md` estiver em `done`, volte-a para `approved`, e se `REVIEW.md` estiver em `approved`, volte-o para `draft` preservando `reviewed_commit`.
4. Em `bugfix`, escreva o teste no arquivo de teste da unidade, confirme que falha pelo motivo descrito e registre o arquivo em `<spec_dir>/tests.sha256` (trocando a linha se já existir).
5. Faça só a correção aprovada, com `# sdd-task: <caminho da TASK.md>` no topo dos arquivos novos e editados em `src/`.
6. Rode `SDD_TEST_CMD` e `SDD_CHECK_CMD` até passarem. Depois de 3 tentativas sem avanço, pare e mostre o diagnóstico.
7. Se `<spec_dir>/tests.sha256` existir, confira com `sha256sum -c <spec_dir>/tests.sha256`. Ponha a `TASK.md` em `done` e atualize o painel da `SPEC.md`.

A revisão vem depois, em `sdd-review`, e pode juntar vários fast-tracks.
