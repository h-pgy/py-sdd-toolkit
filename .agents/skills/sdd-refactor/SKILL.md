---
name: sdd-refactor
description: >-
  Etapa 7 do SDD (refactor) em modo manual (sem CLI). Executa task do tipo
  refactor sem mudar comportamento nem contrato, com os testes travados por
  hash. Só move ou renomeia teste quando a TASK.md aprovada lista os arquivos.
---

# Refactor (`sdd-refactor`, etapa 7)

## 1. Antes de começar
1. Confira o gate comum (`sdd-workflow`, seção 3). Só `refactor` passa por aqui.
2. Leia a `TASK.md`, a `SPEC.md`, `guidelines/project/architecture.md`, os guias que `guidelines/py_sdd_toolkit/architecture_standard/reading_guide.md` e `guidelines/py_sdd_toolkit/code_conventions/reading_guide.md` indicarem e, se houver testes que mudam, a seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`.
3. Rode `SDD_TEST_CMD` (se houver testes que mudam, anote a contagem inicial na `TASK.md`): a suíte está verde e `sha256sum -c <spec_dir>/tests.sha256` passa, se o arquivo existir. Ao retomar, vale o gate comum.

## 2. Refatorar
1. Aplique só as melhorias aprovadas na `TASK.md`. Se o comportamento ou um contrato público precisar mudar, pare: a task muda de tipo em `sdd-breakdown`, seção 5.
2. Se o código a mudar não tem teste, pare: nada provaria que o comportamento se manteve. Antes vem um `bugfix` só com os testes.
3. Não altere teste. A exceção são os que a `TASK.md` lista para mover, renomear ou atualizar imports, como diz a seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`.
4. Só edite arquivo existente em `allowed_existing_files` e ponha `# sdd-task: <caminho da TASK.md>` no topo dos arquivos de código novos e editados em `src/`. Se precisar de outro arquivo, siga `guidelines/py_sdd_toolkit/code_conventions/task_isolation.md`.

## 3. Fechar
1. Rode `SDD_TEST_CMD` e `SDD_CHECK_CMD` até passarem. Depois de 3 tentativas sem avanço, pare e mostre o diagnóstico.
2. Se mudou testes, acerte os hashes (seção 4 de `guidelines/py_sdd_toolkit/testing_standard.md`) e confirme em `git status --short -uall -- tests/` que só mudaram os listados. Rode `sha256sum -c <spec_dir>/tests.sha256` sempre que o arquivo existir.
3. Ponha a `TASK.md` em `done` e atualize o painel da `SPEC.md`.
