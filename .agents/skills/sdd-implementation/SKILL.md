---
name: sdd-implementation
description: >-
  Etapa 5 do SDD (implementação, fase Green) em modo manual (sem CLI), por task
  do tipo task, bugfix ou chore. Implementa só o escopo da TASK.md, sem tocar
  nos testes travados, até a suíte e o linter passarem.
---

# Implementação (`sdd-implementation`, etapa 5)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3). `refactor` vai para `sdd-refactor`.
2. Em `task` e `bugfix`, `TESTS.md` está em `locked`, `sha256sum -c <spec_dir>/tests.sha256` passa e `SDD_TEST_CMD` falha só nos testes novos e antigos reescritos pelo contrato.
3. Em `chore`, `SDD_TEST_CMD` está verde e `sha256sum -c <spec_dir>/tests.sha256` passa, se o arquivo existir.
4. Leia a `TASK.md`, a `SPEC.md` e, se houver, o `TESTS.md`. Para escrever código, leia também `guidelines/project/architecture.md` e só os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicarem para o que vai escrever.

## 2. Implementar
1. Faça só o que está na `TASK.md`, reutilizando o código que ela aponta. Melhoria fora do escopo vai para o resumo final.
2. Só edite arquivo existente em `allowed_existing_files` e ponha `# sdd-task: <caminho da TASK.md>` no topo dos arquivos de código novos e editados em `src/`. Se precisar de outro arquivo, siga `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`.
3. O usuário leu e aprovou a lógica central mostrada na `TASK.md`. Se precisar mudá-la, diga no resumo final o que mudou e por quê.
4. Não altere teste. Se um estiver errado ou faltar, pare e siga a seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`.
5. Se uma `chore` precisar de lógica testável, pare: ela vira `task` em `sdd-breakdown`, seção 5.
6. Em UI, siga o `mock.html` aprovado e use os tokens e componentes de `guidelines/project/design_system.md`.

## 3. Fechar
1. Rode `SDD_TEST_CMD` e `SDD_CHECK_CMD` até passarem. Depois de 3 tentativas sem avanço, pare e mostre o diagnóstico, o que tentou e o erro.
2. Confira os critérios da `TASK.md` e rode `sha256sum -c <spec_dir>/tests.sha256` de novo, se o arquivo existir.
3. Ponha a `TASK.md` em `done` e atualize o painel da `SPEC.md`.
4. No resumo, liste arquivos alterados, resultado dos comandos e tudo que precisou de autorização.
